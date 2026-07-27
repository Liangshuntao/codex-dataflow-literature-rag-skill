# Retrieval evaluation

## Build an independent benchmark

Create questions that reflect the user's real evidence needs. For each question, record the expected document or chunk IDs and the evidence span if available.

Do not rely only on questions copied from titles or abstracts. Such queries leak lexical clues and usually overestimate performance. Include paraphrases, terminology variants, negative controls, and questions requiring precise source attribution.

Keep an untouched evaluation set. Tune retrieval on a separate development set.

## Report

Report at least:

- corpus and benchmark versions
- number of questions
- retrieval configuration, embedding model, chunking method, and top-k
- Hit@1, Hit@3, Hit@5, and MRR
- failures grouped by cause: ingestion, chunking, vocabulary, ranking, missing source, or ambiguous gold label
- citation/provenance completeness

Compare new methods against a simple baseline. Do not claim that hybrid retrieval or reranking is better unless the independent benchmark improves.

Retrieval metrics show whether expected evidence was found, not whether a scientific claim is true. Require human review of source text, study design, and claim fit.
