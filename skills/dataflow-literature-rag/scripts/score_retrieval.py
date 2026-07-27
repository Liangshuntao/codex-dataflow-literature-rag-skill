#!/usr/bin/env python3
"""Score retrieval JSONL containing expected_ids and retrieved_ids arrays."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--ks", nargs="+", type=int, default=[1, 3, 5])
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    path = args.input.resolve()
    if not path.is_file():
        raise SystemExit(f"Benchmark JSONL not found: {path}")
    if any(k < 1 for k in args.ks):
        raise SystemExit("All k values must be positive")

    hits = {k: 0 for k in sorted(set(args.ks))}
    reciprocal_rank = 0.0
    count = 0

    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            record = json.loads(raw)
            expected = record.get("expected_ids")
            retrieved = record.get("retrieved_ids")
            if not isinstance(expected, list) or not expected:
                raise SystemExit(f"Line {line_number}: expected_ids must be a non-empty list")
            if not isinstance(retrieved, list):
                raise SystemExit(f"Line {line_number}: retrieved_ids must be a list")

            expected_set = {str(value) for value in expected}
            retrieved_ids = [str(value) for value in retrieved]
            count += 1
            for k in hits:
                if expected_set.intersection(retrieved_ids[:k]):
                    hits[k] += 1
            for rank, record_id in enumerate(retrieved_ids, start=1):
                if record_id in expected_set:
                    reciprocal_rank += 1.0 / rank
                    break

    if count == 0:
        raise SystemExit("Benchmark contains no records")
    report = {
        "questions": count,
        "hit_at_k": {str(k): hits[k] / count for k in hits},
        "mrr": reciprocal_rank / count,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
