---
name: dataflow-literature-rag
description: Build and maintain provenance-preserving literature and document corpora with DataFlow and local retrieval tools. Use when Codex needs to inventory, ingest, clean, deduplicate, normalize, chunk, index, search, or evaluate collections of PDFs, PubMed exports, abstracts, Markdown notes, SOPs, CSV/JSONL files, or other research documents; preserve PMID, DOI, page, file, and source provenance; build or audit local RAG/vector retrieval; create a traceable literature assistant; or prepare a verified literature-to-training handoff when curated documents will become LLM training examples. Do not use for raw omics matrices, Seurat/Scanpy analysis, QC, clustering, differential expression, CellChat, or ordinary single-paper explanation without a corpus workflow.
---

# DataFlow Literature RAG

## Core rule

Use DataFlow as a document-data governance layer: preserve originals, transform copies, record lineage, and verify every stage. Do not treat retrieval output as scientific truth or use DataFlow to analyze raw omics objects.

DataFlow is optional. Prefer a smaller deterministic parser or validator when it fully satisfies the request; add DataFlow when pipeline composition, repeatability, scale, or operator-level provenance materially helps.

## Companion training-data workflow

If the request converts a curated corpus into pretraining, SFT, conversation, preference/DPO, reasoning, or other trainer-ready examples, hand a frozen, verified corpus snapshot to `dataflow-build-training-data`.

Read `references/handoff-contract.md`, export stable document/chunk IDs with source text and provenance, and run `scripts/validate_handoff.py` for the declared intended use. Keep ingestion, citation, indexing, retrieval, and RAG evaluation in this skill. Do not generate training labels or run model training here.

## Workflow

1. State briefly that this skill is being used.
2. Check `TASK_SUMMARY.md` and `NEW_SESSION_HANDOFF.md` first. If absent, inventory filenames, sizes, extensions, and schemas without opening large files. Use `scripts/inspect_corpus.py` when useful.
3. Classify the request with `references/routing.md`. If scientific bioinformatics analysis is also requested, use `ks-bioinformatics-analysis` for that layer and keep this skill limited to documents and retrieval.
4. Create an explicit plan before implementation. Cover inputs, privacy/network limits, document and chunk units, deduplication keys, provenance fields, cleaning/chunking method, retrieval method, evaluation set, outputs, and checkpoints.
5. Explain the source, destination, and impact before installing packages, downloading models/data, uploading documents, changing `PATH`, or modifying shared environments. Wait for explicit approval.
6. Work in a project directory with `logs/`, `results/`, and `scripts/`. Preserve source files and refuse silent overwrite. Update `TASK_SUMMARY.md` only after outputs and checks for a stage are complete.
7. Define the record contract before transforming data. Read `references/provenance-schema.md` and retain stable `doc_id` and `chunk_id` values plus available PMID, DOI, title, source file/URL, page, query, and retrieval-set metadata.
8. Start with a small representative slice. Validate counts, hashes, required fields, duplicate IDs, encoding, and source-to-output traceability before scaling.
9. Evaluate retrieval with independent evidence questions. Read `references/evaluation.md`; report Hit@k and MRR with the benchmark size and limitations. Do not use title-derived queries as the only test.
10. When training examples are requested, freeze a versioned handoff JSONL, validate it against the intended use, and pass it to `dataflow-build-training-data`. Never pass a mutable vector-store row order or unreviewed retrieval result as training truth.
11. Report what is implemented, what was verified, and what still requires human scientific or rights review.

## Bundled scripts

- `scripts/inspect_corpus.py`: create a metadata-only corpus inventory.
- `scripts/prepare_pubmed_jsonl.py`: convert a PubMed-style CSV into provenance-preserving JSONL.
- `scripts/validate_provenance_jsonl.py`: check IDs, text, provenance, and duplicate records.
- `scripts/score_retrieval.py`: score a JSONL retrieval benchmark with Hit@k and MRR.
- `scripts/validate_handoff.py`: validate a frozen literature-to-training handoff, rights coverage, stable grouping, and scientific-review status.

Run scripts with `--help` before use. Adapt field names and thresholds to the current corpus; never copy pilot-specific paths or values.
