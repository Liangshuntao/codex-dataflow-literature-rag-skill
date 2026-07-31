#!/usr/bin/env python3
"""Validate a frozen literature-to-training JSONL handoff."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SCHEMA_VERSION = "1.0"
REQUIRED_STRINGS = (
    "handoff_schema_version",
    "corpus_id",
    "corpus_version",
    "literature_skill_version",
    "record_unit",
    "doc_id",
    "source_group_id",
    "text",
    "source_sha256",
    "license_status",
    "privacy_classification",
    "scientific_review_status",
)
PROVENANCE_FIELDS = ("pmid", "doi", "source_file", "source_url")
LICENSE_STATUSES = {"approved", "conditional", "unknown", "restricted", "denied"}
PRIVACY_CLASSES = {"public", "internal", "restricted", "sensitive"}
REVIEW_STATUSES = {"approved", "pending", "not_reviewed", "rejected"}
RECORD_UNITS = {"document", "chunk"}
SHA256_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument(
        "--intended-use",
        help="Require this use to be present in allowed_uses.",
    )
    parser.add_argument(
        "--require-scientific-approval",
        action="store_true",
        help="Reject records whose scientific_review_status is not approved.",
    )
    parser.add_argument("--max-errors", type=int, default=30)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    path = args.input.resolve()
    if not path.is_file():
        raise SystemExit(f"JSONL file not found: {path}")
    if args.max_errors < 1:
        raise SystemExit("--max-errors must be at least 1")

    errors: list[dict[str, object]] = []
    total_errors = 0
    records = 0
    seen_ids: set[str] = set()
    corpus_keys: set[tuple[str, str]] = set()
    doc_groups: dict[str, str] = {}
    doc_hashes: dict[str, str] = {}
    license_counts: dict[str, int] = {}
    review_counts: dict[str, int] = {}

    def add_error(line: int, message: str) -> None:
        nonlocal total_errors
        total_errors += 1
        if len(errors) < args.max_errors:
            errors.append({"line": line, "message": message})

    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            records += 1
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                add_error(line_number, f"invalid JSON: {exc.msg}")
                continue
            if not isinstance(record, dict):
                add_error(line_number, "record is not a JSON object")
                continue

            for field in REQUIRED_STRINGS:
                if not isinstance(record.get(field), str) or not record[field].strip():
                    add_error(line_number, f"missing or empty string: {field}")

            schema_version = str(record.get("handoff_schema_version", "")).strip()
            if schema_version and schema_version != SCHEMA_VERSION:
                add_error(
                    line_number,
                    f"unsupported handoff_schema_version: {schema_version}",
                )

            record_unit = str(record.get("record_unit", "")).strip()
            if record_unit and record_unit not in RECORD_UNITS:
                add_error(line_number, f"invalid record_unit: {record_unit}")
            chunk_id = str(record.get("chunk_id", "")).strip()
            doc_id = str(record.get("doc_id", "")).strip()
            if record_unit == "chunk" and not chunk_id:
                add_error(line_number, "chunk record is missing chunk_id")
            record_id = chunk_id if record_unit == "chunk" else doc_id
            if record_id:
                if record_id in seen_ids:
                    add_error(line_number, f"duplicate record ID: {record_id}")
                seen_ids.add(record_id)

            if not any(str(record.get(field, "")).strip() for field in PROVENANCE_FIELDS):
                add_error(line_number, "missing source provenance")

            source_hash = str(record.get("source_sha256", "")).strip()
            if source_hash and not SHA256_PATTERN.fullmatch(source_hash):
                add_error(line_number, "source_sha256 is not a 64-character hex digest")

            source_group = str(record.get("source_group_id", "")).strip()
            if doc_id and source_group:
                previous_group = doc_groups.setdefault(doc_id, source_group)
                if previous_group != source_group:
                    add_error(
                        line_number,
                        f"doc_id maps to multiple source_group_id values: {doc_id}",
                    )
            if doc_id and source_hash:
                previous_hash = doc_hashes.setdefault(doc_id, source_hash.lower())
                if previous_hash != source_hash.lower():
                    add_error(
                        line_number,
                        f"doc_id maps to multiple source_sha256 values: {doc_id}",
                    )

            corpus_id = str(record.get("corpus_id", "")).strip()
            corpus_version = str(record.get("corpus_version", "")).strip()
            if corpus_id and corpus_version:
                corpus_keys.add((corpus_id, corpus_version))

            license_status = str(record.get("license_status", "")).strip()
            if license_status:
                license_counts[license_status] = license_counts.get(license_status, 0) + 1
                if license_status not in LICENSE_STATUSES:
                    add_error(line_number, f"invalid license_status: {license_status}")

            allowed_uses = record.get("allowed_uses")
            if (
                not isinstance(allowed_uses, list)
                or not allowed_uses
                or any(not isinstance(value, str) or not value.strip() for value in allowed_uses)
            ):
                add_error(line_number, "allowed_uses must be a non-empty string array")
                allowed_uses = []
            elif len(set(allowed_uses)) != len(allowed_uses):
                add_error(line_number, "allowed_uses contains duplicate values")
            if args.intended_use:
                if args.intended_use not in allowed_uses:
                    add_error(
                        line_number,
                        f"intended use is not allowed: {args.intended_use}",
                    )
                if license_status not in {"approved", "conditional"}:
                    add_error(
                        line_number,
                        f"license_status does not permit intended use: {license_status}",
                    )
                if (
                    license_status == "conditional"
                    and not str(record.get("license_conditions", "")).strip()
                ):
                    add_error(
                        line_number,
                        "conditional license_status requires license_conditions",
                    )

            privacy = str(record.get("privacy_classification", "")).strip()
            if privacy and privacy not in PRIVACY_CLASSES:
                add_error(line_number, f"invalid privacy_classification: {privacy}")

            review_status = str(record.get("scientific_review_status", "")).strip()
            if review_status:
                review_counts[review_status] = review_counts.get(review_status, 0) + 1
                if review_status not in REVIEW_STATUSES:
                    add_error(
                        line_number,
                        f"invalid scientific_review_status: {review_status}",
                    )
            if args.require_scientific_approval and review_status != "approved":
                add_error(
                    line_number,
                    f"scientific review is not approved: {review_status}",
                )

    if records == 0:
        add_error(0, "no records found")
    if len(corpus_keys) > 1:
        add_error(0, "handoff contains multiple corpus_id/corpus_version pairs")

    report = {
        "input": str(path),
        "handoff_schema_version": SCHEMA_VERSION,
        "records": records,
        "unique_record_ids": len(seen_ids),
        "corpus_versions": [
            {"corpus_id": corpus_id, "corpus_version": corpus_version}
            for corpus_id, corpus_version in sorted(corpus_keys)
        ],
        "license_status_counts": dict(sorted(license_counts.items())),
        "scientific_review_status_counts": dict(sorted(review_counts.items())),
        "intended_use": args.intended_use,
        "scientific_approval_required": args.require_scientific_approval,
        "valid": total_errors == 0,
        "error_count": total_errors,
        "errors_shown": errors,
        "error_output_truncated": total_errors > len(errors),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
