# Provenance schema

## Document record

Keep records flat where practical:

| Field | Requirement | Meaning |
|---|---|---|
| `doc_id` | required | Stable identifier, such as `pubmed:12345678` |
| `raw_content` | required | Original normalized document text before chunking |
| `source_type` | required | `pubmed`, `pdf`, `markdown`, `sop`, or another declared type |
| `title` | recommended | Document title |
| `pmid` | when available | PubMed identifier as a string |
| `doi` | when available | DOI in normalized form |
| `source_file` | for local files | Source path or project-relative path |
| `source_url` | for web sources | Canonical source URL |
| `source_page` | for paged files | Original page number or range |
| `source_query` | for search exports | Query used to obtain the record |
| `retrieval_set` | recommended | Named acquisition batch or dataset version |
| `source_sha256` | recommended | Hash of the immutable source file |
| `ingested_at` | recommended | ISO 8601 timestamp |

Never manufacture missing identifiers. Use an explicit null/empty value or omit an optional field.

## Chunk record

Retain document fields and add:

| Field | Requirement | Meaning |
|---|---|---|
| `chunk_id` | required | Stable ID derived from `doc_id` and deterministic chunk order |
| `doc_id` | required | Parent document ID |
| `raw_chunk` | required | Chunk text |
| `chunk_index` | required | Zero-based deterministic position |
| `char_start` / `char_end` | recommended | Character offsets in `raw_content` |
| `page_start` / `page_end` | for PDFs | Original page range |
| `chunk_method` | recommended | Method and key parameters |

Do not derive `chunk_id` from vector-store row order. Rebuilding the index must preserve IDs when source text and chunking parameters are unchanged.

## Stage checks

At every transformation:

1. Record input/output paths, counts, timestamps, script/config identity, and hashes where feasible.
2. Compare expected and observed counts.
3. Check required fields, empty text, invalid encoding, duplicate `doc_id`/`chunk_id`, and orphan chunks.
4. Sample records and trace them back to the exact source.
5. Preserve originals and write a new output artifact.
