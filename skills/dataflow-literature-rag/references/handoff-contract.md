# Literature-to-training handoff contract

Use this contract only when a frozen literature corpus will become source material for `dataflow-build-training-data`. A retrieval hit is not a training label. Complete scientific and rights review separately.

## Handoff record

Write one UTF-8 JSON object per document or chunk:

| Field | Requirement | Meaning |
|---|---|---|
| `handoff_schema_version` | required | Contract version; currently `1.0` |
| `corpus_id` | required | Stable corpus name |
| `corpus_version` | required | Immutable corpus release version |
| `literature_skill_version` | required | Skill version that produced the handoff |
| `record_unit` | required | `document` or `chunk` |
| `doc_id` | required | Stable parent-document ID |
| `chunk_id` | for chunks | Stable chunk ID |
| `source_group_id` | required | Immutable split group, normally `doc_id` |
| `text` | required | Frozen source text supplied to the downstream builder |
| `source_sha256` | required | SHA-256 of the immutable source document |
| `license_status` | required | `approved`, `conditional`, `unknown`, `restricted`, or `denied` |
| `allowed_uses` | required | Declared uses such as `retrieval`, `internal_training`, `external_training`, `redistribution`, or `evaluation` |
| `license_conditions` | when conditional | Conditions that must remain true for the declared use |
| `privacy_classification` | required | `public`, `internal`, `restricted`, or `sensitive` |
| `scientific_review_status` | required | `approved`, `pending`, `not_reviewed`, or `rejected` |
| `pmid`, `doi`, `source_file`, `source_url` | at least one | Source provenance; never invent a missing identifier |

Recommended fields include `title`, `page_start`, `page_end`, `char_start`, `char_end`, `transformation_version`, `released_at`, and `evidence_spans`.

Example using synthetic text:

```json
{"handoff_schema_version":"1.0","corpus_id":"demo-literature","corpus_version":"1.0.0","literature_skill_version":"0.2.0","record_unit":"chunk","doc_id":"pubmed:00000000","chunk_id":"pubmed:00000000#chunk-000","source_group_id":"pubmed:00000000","text":"Synthetic example text.","source_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","license_status":"approved","allowed_uses":["retrieval","internal_training"],"privacy_classification":"public","scientific_review_status":"approved","pmid":"00000000"}
```

## Validation and release gates

Run:

```bash
python scripts/validate_handoff.py \
  --input results/literature_training_handoff.jsonl \
  --intended-use internal_training \
  --require-scientific-approval
```

The validator checks required fields, duplicate record IDs, stable document grouping, source-hash consistency, declared-use coverage, and review status. It does not grant permission or perform scientific adjudication.

Do not hand a record downstream when:

- its declared intended use is absent from `allowed_uses`;
- `license_status` is `unknown`, `restricted`, or `denied`;
- `license_status` is `conditional` but `license_conditions` is empty;
- required human or institutional review is incomplete;
- its provenance cannot be traced to an immutable source;
- a retrieval result has not been verified against the source text.

## Split and lineage rules

Keep all derivatives of a document in one downstream split. Use `source_group_id` as the immutable grouping key unless a stricter family-level key is required. Do not use vector-store row numbers, generated sample IDs, or chunk order as split groups.

The downstream dataset manifest should retain:

```json
{
  "source_corpus": {
    "corpus_id": "demo-literature",
    "corpus_version": "1.0.0",
    "handoff_schema_version": "1.0",
    "handoff_sha256": "<sha256-of-handoff-jsonl>",
    "literature_skill_version": "0.2.0"
  }
}
```

Any change to source text, provenance, permission status, review status, chunking, or included records requires a new `corpus_version` and a newly hashed handoff. Any downstream label, prompt, split, or filter change requires a new training-dataset version.

## Compatibility

| Literature RAG Skill | Handoff schema | Training Data Skill | Status |
|---|---|---|---|
| `>=0.2.0` | `1.0` | `>=0.2.0` | supported |

Older corpus exports can be migrated only by creating a new immutable corpus version and passing the current validator. Do not relabel an old mutable export as schema `1.0`.
