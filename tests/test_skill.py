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
        self.assertEqual(len(scripts), 4)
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


if __name__ == "__main__":
    unittest.main()
