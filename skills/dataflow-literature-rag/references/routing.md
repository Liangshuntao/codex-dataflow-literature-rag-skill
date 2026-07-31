# Routing boundaries

## Use this skill

Use it for a collection-level workflow involving one or more of:

- PubMed CSV/XML exports, abstracts, PDFs, Markdown notes, SOPs, or mixed research documents
- inventory, parsing, cleaning, normalization, deduplication, or chunking
- document lineage, stable IDs, hashes, page/source citations, or audit trails
- local embeddings, vector indexes, hybrid retrieval, RAG, or retrieval evaluation
- updating or auditing an existing document knowledge base

## Do not use this skill

Do not trigger it for:

- a simple explanation or summary of one paper when no corpus workflow is requested
- raw count matrices, FASTQ/BAM/VCF files, Seurat/Scanpy objects, QC, clustering, differential expression, trajectory, CellChat, or other omics computations
- literature lookup that does not create or maintain a local corpus

## Combined bioinformatics and literature requests

Use `ks-bioinformatics-analysis` first to plan scientific analysis. Use this skill only for the literature/document branch. Join the branches through explicit outputs such as a claim-evidence ledger, PMID/DOI list, or cited evidence table; never pass an omics matrix through DataFlow.

## Combined literature and training-data requests

Use this skill first to build and freeze the source corpus. Read `handoff-contract.md`, validate the handoff for its declared intended use, and then pass the immutable JSONL to `dataflow-build-training-data`.

Keep document acquisition, cleaning, citation, indexing, retrieval, and RAG evaluation here. Keep label generation, scientific annotation, grouped train/validation/test splitting, leakage auditing, and trainer packaging in the downstream skill.

## Tool choice

Use the smallest adequate implementation:

1. Use standard parsing and validation for a small, simple, one-off corpus.
2. Add DataFlow operators when reusable pipeline stages, scale, or traceability justify them.
3. Add embeddings/vector search only when semantic retrieval is required.
4. Add hybrid retrieval or reranking only after a baseline and independent benchmark exist.
