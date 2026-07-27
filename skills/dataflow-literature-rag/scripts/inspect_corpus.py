#!/usr/bin/env python3
"""Create a metadata-only inventory of a research document corpus."""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from pathlib import Path


DEFAULT_EXTENSIONS = {
    ".csv", ".docx", ".htm", ".html", ".json", ".jsonl", ".md",
    ".parquet", ".pdf", ".txt", ".xml",
}
SKIP_DIRS = {
    ".git", ".venv", "__pycache__", "cache", "logs", "node_modules",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Corpus root")
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    parser.add_argument(
        "--extensions",
        nargs="*",
        help="Extensions to include (default: common research documents)",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite output")
    return parser.parse_args()


def normalize_extensions(values: list[str] | None) -> set[str]:
    if not values:
        return DEFAULT_EXTENSIONS
    return {value.lower() if value.startswith(".") else f".{value.lower()}" for value in values}


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        raise SystemExit(f"Corpus root is not a directory: {root}")

    extensions = normalize_extensions(args.extensions)
    records: list[dict[str, object]] = []
    ignored_files = 0
    errors: list[str] = []

    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        current_path = Path(current)
        for name in sorted(files):
            path = current_path / name
            if path.suffix.lower() not in extensions:
                ignored_files += 1
                continue
            try:
                stat = path.stat()
                records.append(
                    {
                        "path": path.relative_to(root).as_posix(),
                        "extension": path.suffix.lower(),
                        "bytes": stat.st_size,
                        "modified_ns": stat.st_mtime_ns,
                    }
                )
            except OSError as exc:
                errors.append(f"{path}: {exc}")

    report = {
        "root": str(root),
        "file_count": len(records),
        "total_bytes": sum(int(item["bytes"]) for item in records),
        "extensions": dict(sorted(Counter(str(item["extension"]) for item in records).items())),
        "ignored_file_count": ignored_files,
        "errors": errors,
        "files": records,
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)

    if args.output:
        output = args.output.resolve()
        if output.exists() and not args.force:
            raise SystemExit(f"Output exists; use --force to overwrite: {output}")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
