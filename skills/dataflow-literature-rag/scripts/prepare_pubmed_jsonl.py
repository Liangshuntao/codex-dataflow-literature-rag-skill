#!/usr/bin/env python3
"""Convert a PubMed-style CSV export into provenance-preserving JSONL."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Input CSV")
    parser.add_argument("--output", required=True, type=Path, help="Output JSONL")
    parser.add_argument("--limit", type=int, help="Maximum unique records")
    parser.add_argument("--score-field", default="Relevance_Score")
    parser.add_argument("--min-score", type=float)
    parser.add_argument("--retrieval-set", help="Acquisition batch or dataset version")
    parser.add_argument("--source-query", help="PubMed query used for acquisition")
    parser.add_argument("--force", action="store_true", help="Overwrite output")
    return parser.parse_args()


def parse_float(value: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("-inf")


def parse_year(value: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return -1


def get(row: dict[str, str], field: str) -> str:
    lookup = {key.casefold(): value for key, value in row.items() if key}
    return (lookup.get(field.casefold()) or "").strip()


def main() -> int:
    args = parse_args()
    source = args.input.resolve()
    output = args.output.resolve()
    if not source.is_file():
        raise SystemExit(f"Input CSV not found: {source}")
    if output.exists() and not args.force:
        raise SystemExit(f"Output exists; use --force to overwrite: {output}")
    if args.limit is not None and args.limit < 1:
        raise SystemExit("--limit must be positive")

    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit("Input CSV contains no records")

    required = ("PMID", "Title", "Abstract")
    missing_columns = [
        field for field in required
        if field.casefold() not in {key.casefold() for key in rows[0]}
    ]
    if missing_columns:
        raise SystemExit(f"Missing required columns: {', '.join(missing_columns)}")

    ranked = sorted(
        enumerate(rows, start=2),
        key=lambda item: (
            -parse_float(get(item[1], args.score_field)),
            -parse_year(get(item[1], "Year")),
            get(item[1], "PMID"),
            item[0],
        ),
    )

    records: list[dict[str, object]] = []
    seen_pmids: set[str] = set()
    skipped_empty = 0
    skipped_score = 0
    skipped_duplicate = 0

    for row_number, row in ranked:
        pmid = get(row, "PMID")
        title = get(row, "Title")
        abstract = get(row, "Abstract")
        score = parse_float(get(row, args.score_field))
        if not pmid or not title or not abstract:
            skipped_empty += 1
            continue
        if args.min_score is not None and score < args.min_score:
            skipped_score += 1
            continue
        if pmid in seen_pmids:
            skipped_duplicate += 1
            continue
        seen_pmids.add(pmid)

        record: dict[str, object] = {
            "doc_id": f"pubmed:{pmid}",
            "source_type": "pubmed",
            "pmid": pmid,
            "doi": get(row, "DOI"),
            "title": title,
            "abstract": abstract,
            "raw_content": f"{title}\n\n{abstract}",
            "year": get(row, "Year"),
            "journal": get(row, "Journal"),
            "authors": get(row, "Authors"),
            "source_file": str(source),
            "source_row": row_number,
        }
        score_text = get(row, args.score_field)
        if score_text:
            record["relevance_score"] = score_text
        if args.retrieval_set:
            record["retrieval_set"] = args.retrieval_set
        if args.source_query:
            record["source_query"] = args.source_query
        records.append(record)
        if args.limit is not None and len(records) >= args.limit:
            break

    if not records:
        raise SystemExit("No valid records remained after filtering")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(
        json.dumps(
            {
                "input_rows": len(rows),
                "output_rows": len(records),
                "skipped_empty_required_fields": skipped_empty,
                "skipped_below_min_score": skipped_score,
                "skipped_duplicate_pmid": skipped_duplicate,
                "output": str(output),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
