# Codex DataFlow Literature RAG Skill

A Codex skill for building provenance-preserving literature corpora and local retrieval workflows from PubMed exports, PDFs, Markdown notes, SOPs, CSV/JSONL files, and other research documents.

> This is an independent community project. It is not an official OpenDCAI/DataFlow or OpenAI project.

## What it does

- inventories document collections without opening large files by default
- preserves stable document/chunk IDs and source provenance
- prepares PubMed-style CSV exports as JSONL
- validates IDs, text fields, and source metadata
- guides cleaning, deduplication, chunking, indexing, and local RAG
- evaluates retrieval with Hit@k and MRR
- routes mixed bioinformatics/document requests without sending raw omics objects through DataFlow

The skill treats DataFlow as an optional document-data governance layer. It does not claim that retrieval results establish scientific truth.

## Install

Clone the repository and copy the skill folder into your Codex skills directory.

### PowerShell

```powershell
git clone https://github.com/Liangshuntao/codex-dataflow-literature-rag-skill.git
Copy-Item -Recurse codex-dataflow-literature-rag-skill\skills\dataflow-literature-rag "$env:USERPROFILE\.codex\skills\dataflow-literature-rag"
```

### macOS/Linux

```bash
git clone https://github.com/Liangshuntao/codex-dataflow-literature-rag-skill.git
cp -R codex-dataflow-literature-rag-skill/skills/dataflow-literature-rag ~/.codex/skills/dataflow-literature-rag
```

Start a new Codex task after installation so the skill catalog refreshes.

## Example prompts

```text
Build a traceable local search corpus from these PubMed CSV files and PDFs.
```

```text
Audit this literature RAG pipeline for missing PMID, DOI, page, and source provenance.
```

```text
Evaluate my local literature retriever with independent evidence questions.
```

## Repository layout

```text
skills/dataflow-literature-rag/
├── SKILL.md
├── agents/openai.yaml
├── references/
└── scripts/
```

The bundled scripts use the Python standard library. DataFlow, embedding models, vector databases, OCR tools, and scientific APIs are intentionally not installed automatically. When a workflow needs them, the skill requires explaining source, destination, privacy impact, and environment changes before installation or upload.

See the [DataFlow documentation](https://opendcai.github.io/DataFlow-Doc/) for DataFlow itself.

## Validate

```bash
python -m pip install pyyaml
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
