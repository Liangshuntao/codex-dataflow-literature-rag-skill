#!/usr/bin/env python3
"""Validate identifiers, text, and source provenance in a JSONL corpus."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


PROVENANCE_FIELDS = ("pmid", "doi", "source_file", "source_url")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--id-field", default="doc_id")
    parser.add_argument("--text-field", default="raw_content")
    parser.add_argument("--require", nargs="*", default=[])
    parser.add_argument("--max-errors", type=int, default=20)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    path = args.input.resolve()
    if not path.is_file():
        raise SystemExit(f"JSONL file not found: {path}")

    seen: set[str] = set()
    errors: list[dict[str, object]] = []
    count = 0

    def add_error(line: int, message: str) -> None:
        if len(errors) < args.max_errors:
            errors.append({"line": line, "message": message})

    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            count += 1
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                add_error(line_number, f"invalid JSON: {exc.msg}")
                continue
            if not isinstance(record, dict):
                add_error(line_number, "record is not a JSON object")
                continue

            record_id = str(record.get(args.id_field, "")).strip()
            text = str(record.get(args.text_field, "")).strip()
            if not record_id:
                add_error(line_number, f"missing {args.id_field}")
            elif record_id in seen:
                add_error(line_number, f"duplicate {args.id_field}: {record_id}")
            else:
                seen.add(record_id)
            if not text:
                add_error(line_number, f"missing {args.text_field}")
            if not any(str(record.get(field, "")).strip() for field in PROVENANCE_FIELDS):
                add_error(line_number, "missing source provenance")
            for field in args.require:
                if not str(record.get(field, "")).strip():
                    add_error(line_number, f"missing required field: {field}")

    if count == 0:
        add_error(0, "no records found")
    report = {
        "input": str(path),
        "records": count,
        "unique_ids": len(seen),
        "valid": not errors,
        "errors_shown": errors,
        "error_output_truncated": len(errors) >= args.max_errors,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
