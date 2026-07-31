from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "dataflow-literature-rag"
SCRIPTS = SKILL / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"


def run_script(name: str, *args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *(str(arg) for arg in args)],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class SkillValidationTests(unittest.TestCase):
    def test_skill_frontmatter(self) -> None:
        content = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\n"))
        _, frontmatter, body = content.split("---", 2)
        metadata = yaml.safe_load(frontmatter)
        self.assertEqual(metadata["name"], "dataflow-literature-rag")
        self.assertIn("PubMed", metadata["description"])
        self.assertLessEqual(len(metadata["description"]), 1024)
        self.assertTrue(body.strip())

    def test_openai_metadata(self) -> None:
        metadata = yaml.safe_load(
            (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        )
        self.assertIn("$dataflow-literature-rag", metadata["interface"]["default_prompt"])
        self.assertTrue(metadata["policy"]["allow_implicit_invocation"])

    def test_all_scripts_have_help(self) -> None:
        scripts = sorted(SCRIPTS.glob("*.py"))
        self.assertEqual(len(scripts), 5)
        for script in scripts:
            result = subprocess.run(
                [sys.executable, str(script), "--help"],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertIn("usage:", result.stdout)

    def test_pubmed_preparation_and_provenance_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "pubmed.jsonl"
            prepared = run_script(
                "prepare_pubmed_jsonl.py",
                "--input",
                FIXTURES / "pubmed.csv",
                "--output",
                output,
            )
            report = json.loads(prepared.stdout)
            self.assertEqual(report["output_rows"], 2)
            self.assertEqual(report["skipped_duplicate_pmid"], 1)

            validated = run_script(
                "validate_provenance_jsonl.py",
                "--input",
                output,
                "--require",
                "pmid",
                "title",
            )
            validation = json.loads(validated.stdout)
            self.assertTrue(validation["valid"])
            self.assertEqual(validation["unique_ids"], 2)

    def test_retrieval_scoring(self) -> None:
        scored = run_script(
            "score_retrieval.py",
            "--input",
            FIXTURES / "benchmark.jsonl",
        )
        metrics = json.loads(scored.stdout)
        self.assertEqual(metrics["questions"], 2)
        self.assertEqual(metrics["hit_at_k"]["1"], 0.5)
        self.assertEqual(metrics["mrr"], 0.75)

    def test_metadata_only_inventory(self) -> None:
        inventory = run_script(
            "inspect_corpus.py",
            "--root",
            FIXTURES,
            "--extensions",
            "csv",
            "jsonl",
        )
        report = json.loads(inventory.stdout)
        self.assertEqual(report["file_count"], 2)
        self.assertEqual(report["errors"], [])

    def test_valid_literature_training_handoff(self) -> None:
        records = [
            {
                "handoff_schema_version": "1.0",
                "corpus_id": "synthetic-corpus",
                "corpus_version": "1.0.0",
                "literature_skill_version": "0.2.0",
                "record_unit": "chunk",
                "doc_id": "doc:001",
                "chunk_id": "doc:001#chunk-000",
                "source_group_id": "doc:001",
                "text": "Synthetic source text one.",
                "source_sha256": "a" * 64,
                "license_status": "approved",
                "allowed_uses": ["retrieval", "internal_training"],
                "privacy_classification": "public",
                "scientific_review_status": "approved",
                "source_url": "https://example.org/doc/001",
            },
            {
                "handoff_schema_version": "1.0",
                "corpus_id": "synthetic-corpus",
                "corpus_version": "1.0.0",
                "literature_skill_version": "0.2.0",
                "record_unit": "chunk",
                "doc_id": "doc:001",
                "chunk_id": "doc:001#chunk-001",
                "source_group_id": "doc:001",
                "text": "Synthetic source text two.",
                "source_sha256": "a" * 64,
                "license_status": "approved",
                "allowed_uses": ["retrieval", "internal_training"],
                "privacy_classification": "public",
                "scientific_review_status": "approved",
                "source_url": "https://example.org/doc/001",
            },
        ]
        with tempfile.TemporaryDirectory() as temporary:
            handoff = Path(temporary) / "handoff.jsonl"
            handoff.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            validated = run_script(
                "validate_handoff.py",
                "--input",
                handoff,
                "--intended-use",
                "internal_training",
                "--require-scientific-approval",
            )
            report = json.loads(validated.stdout)
            self.assertTrue(report["valid"])
            self.assertEqual(report["records"], 2)
            self.assertEqual(report["unique_record_ids"], 2)

    def test_handoff_rejects_unapproved_use(self) -> None:
        record = {
            "handoff_schema_version": "1.0",
            "corpus_id": "synthetic-corpus",
            "corpus_version": "1.0.0",
            "literature_skill_version": "0.2.0",
            "record_unit": "document",
            "doc_id": "doc:restricted",
            "source_group_id": "doc:restricted",
            "text": "Synthetic restricted source text.",
            "source_sha256": "b" * 64,
            "license_status": "restricted",
            "allowed_uses": ["retrieval"],
            "privacy_classification": "restricted",
            "scientific_review_status": "pending",
            "source_file": "synthetic/restricted.txt",
        }
        with tempfile.TemporaryDirectory() as temporary:
            handoff = Path(temporary) / "handoff.jsonl"
            handoff.write_text(json.dumps(record) + "\n", encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "validate_handoff.py"),
                    "--input",
                    str(handoff),
                    "--intended-use",
                    "internal_training",
                    "--require-scientific-approval",
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 1)
            self.assertFalse(report["valid"])
            self.assertGreaterEqual(report["error_count"], 3)

    def test_handoff_rejects_group_and_hash_drift(self) -> None:
        base = {
            "handoff_schema_version": "1.0",
            "corpus_id": "synthetic-corpus",
            "corpus_version": "1.0.0",
            "literature_skill_version": "0.2.0",
            "record_unit": "chunk",
            "doc_id": "doc:001",
            "license_status": "approved",
            "allowed_uses": ["internal_training"],
            "privacy_classification": "public",
            "scientific_review_status": "approved",
            "source_url": "https://example.org/doc/001",
        }
        records = [
            {
                **base,
                "chunk_id": "doc:001#chunk-000",
                "source_group_id": "doc:001",
                "text": "Synthetic source text one.",
                "source_sha256": "a" * 64,
            },
            {
                **base,
                "chunk_id": "doc:001#chunk-001",
                "source_group_id": "doc:001-incorrect",
                "text": "Synthetic source text two.",
                "source_sha256": "b" * 64,
            },
        ]
        with tempfile.TemporaryDirectory() as temporary:
            handoff = Path(temporary) / "handoff.jsonl"
            handoff.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "validate_handoff.py"),
                    "--input",
                    str(handoff),
                    "--intended-use",
                    "internal_training",
                    "--require-scientific-approval",
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            report = json.loads(result.stdout)
            messages = [error["message"] for error in report["errors_shown"]]
            self.assertEqual(result.returncode, 1)
            self.assertTrue(
                any("multiple source_group_id" in message for message in messages)
            )
            self.assertTrue(
                any("multiple source_sha256" in message for message in messages)
            )


if __name__ == "__main__":
    unittest.main()
