# Codex DataFlow Literature RAG Skill

[中文说明](#中文说明) | [English](#english)

## 中文说明

这是一个面向 Codex 的技能，用于将 PubMed 导出、PDF、Markdown 笔记、SOP、CSV/JSONL 等研究文档整理成保留来源谱系的文献语料库和本地检索流程。

> 这是独立的社区项目，并非 OpenDCAI/DataFlow 或 OpenAI 官方项目。

### 功能

- 默认先盘点文件名、大小和格式，避免直接打开大型文件
- 保留稳定的文档/文本块 ID 以及来源信息
- 将 PubMed 风格 CSV 转换为可追溯 JSONL
- 校验 ID、正文、PMID、DOI、文件和页面等来源字段
- 指导文档清洗、去重、分块、索引和本地 RAG
- 使用 Hit@k 和 MRR 评估检索效果
- 将冻结且获准使用的文献语料交接给 `dataflow-build-training-data`
- 校验语料版本、来源分组、许可用途和科学审核状态
- 在生物信息分析与文献整理混合任务中保持清晰边界，不把原始组学对象交给 DataFlow

本技能把 DataFlow 视为可选的文档数据治理层。检索命中只能说明找到了候选证据，不代表科学结论已经成立。

### 与训练数据 Skill 配合

两个 Skill 是上下游关系：

```text
PubMed / PDF / 研究笔记
        ↓
dataflow-literature-rag
清洗、去重、分块、来源验证、检索评估
        ↓
冻结的 literature-to-training handoff
        ↓
dataflow-build-training-data
生成、审核、分组切分、泄漏审计、数据集发布
        ↓
独立的模型训练流程
```

本技能不生成训练标签。需要训练数据时，按照
[`references/handoff-contract.md`](skills/dataflow-literature-rag/references/handoff-contract.md)
导出 JSONL，并运行：

```bash
python skills/dataflow-literature-rag/scripts/validate_handoff.py \
  --input results/literature_training_handoff.jsonl \
  --intended-use internal_training \
  --require-scientific-approval
```

同一 `doc_id` 的所有文本块和衍生训练样本必须共享同一 `source_group_id`，并进入同一个 train、validation 或 test 集合。

兼容关系：

| Literature RAG Skill | Handoff schema | Training Data Skill |
|---|---|---|
| `>=0.2.0` | `1.0` | `>=0.2.0` |

文献正文、来源、许可、审核状态或分块发生变化时，创建新的 `corpus_version`；训练标签、提示词、切分或过滤发生变化时，创建新的训练数据集版本。

### 安装

克隆仓库，然后将技能目录复制到 Codex 的技能目录。

#### PowerShell

```powershell
git clone https://github.com/Liangshuntao/codex-dataflow-literature-rag-skill.git
Copy-Item -Recurse codex-dataflow-literature-rag-skill\skills\dataflow-literature-rag "$env:USERPROFILE\.codex\skills\dataflow-literature-rag"
```

#### macOS/Linux

```bash
git clone https://github.com/Liangshuntao/codex-dataflow-literature-rag-skill.git
cp -R codex-dataflow-literature-rag-skill/skills/dataflow-literature-rag ~/.codex/skills/dataflow-literature-rag
```

安装后请新建一个 Codex 任务，使技能目录重新加载。

### 示例提示词

```text
把这些 PubMed CSV 和 PDF 建成一个可追溯的本地检索语料库。
```

```text
审计这个文献 RAG 流程是否缺少 PMID、DOI、页码或来源信息。
```

```text
使用独立的证据问题评估我的本地文献检索器。
```

```text
把已批准用于内部训练的文献语料冻结并交接给 dataflow-build-training-data。
```

### 仓库结构

```text
skills/dataflow-literature-rag/
├── SKILL.md
├── agents/openai.yaml
├── references/
└── scripts/
```

随附脚本仅使用 Python 标准库。技能不会自动安装 DataFlow、嵌入模型、向量数据库、OCR 工具或科学 API。工作流确实需要这些组件时，技能会要求先说明来源、安装位置、隐私影响和环境变更。

DataFlow 本身的安装和用法请参阅 [DataFlow 官方文档](https://opendcai.github.io/DataFlow-Doc/)。

### 验证

```bash
python -m pip install pyyaml
python -m unittest discover -s tests -v
```

### 许可证

MIT，参见 [LICENSE](LICENSE)。

---

## English

A Codex skill for building provenance-preserving literature corpora and local retrieval workflows from PubMed exports, PDFs, Markdown notes, SOPs, CSV/JSONL files, and other research documents.

> This is an independent community project. It is not an official OpenDCAI/DataFlow or OpenAI project.

### Features

- inventories filenames, sizes, and formats before opening large files
- preserves stable document/chunk IDs and source provenance
- prepares PubMed-style CSV exports as traceable JSONL
- validates IDs, text, PMID, DOI, file, page, and other provenance fields
- guides cleaning, deduplication, chunking, indexing, and local RAG
- evaluates retrieval with Hit@k and MRR
- hands frozen, approved literature records to `dataflow-build-training-data`
- validates corpus versions, stable source groups, permitted uses, and scientific-review status
- keeps clear boundaries in mixed bioinformatics/document tasks without sending raw omics objects through DataFlow

The skill treats DataFlow as an optional document-data governance layer. A retrieval hit identifies candidate evidence; it does not establish a scientific conclusion.

### Working with the training-data skill

The two skills form an upstream/downstream workflow:

```text
PubMed / PDFs / research notes
        ↓
dataflow-literature-rag
clean, deduplicate, chunk, verify provenance, evaluate retrieval
        ↓
frozen literature-to-training handoff
        ↓
dataflow-build-training-data
generate, review, group-split, audit leakage, release dataset
        ↓
separate model-training workflow
```

This skill does not generate training labels. When training data is requested,
export JSONL using
[`references/handoff-contract.md`](skills/dataflow-literature-rag/references/handoff-contract.md)
and run:

```bash
python skills/dataflow-literature-rag/scripts/validate_handoff.py \
  --input results/literature_training_handoff.jsonl \
  --intended-use internal_training \
  --require-scientific-approval
```

All chunks and derived examples from one `doc_id` must share one
`source_group_id` and remain in the same train, validation, or test split.

Compatibility:

| Literature RAG Skill | Handoff schema | Training Data Skill |
|---|---|---|
| `>=0.2.0` | `1.0` | `>=0.2.0` |

Create a new `corpus_version` whenever source text, provenance, permission,
review status, or chunking changes. Create a new training-dataset version
whenever labels, prompts, splits, or filters change.

### Install

Clone the repository and copy the skill folder into your Codex skills directory.

#### PowerShell

```powershell
git clone https://github.com/Liangshuntao/codex-dataflow-literature-rag-skill.git
Copy-Item -Recurse codex-dataflow-literature-rag-skill\skills\dataflow-literature-rag "$env:USERPROFILE\.codex\skills\dataflow-literature-rag"
```

#### macOS/Linux

```bash
git clone https://github.com/Liangshuntao/codex-dataflow-literature-rag-skill.git
cp -R codex-dataflow-literature-rag-skill/skills/dataflow-literature-rag ~/.codex/skills/dataflow-literature-rag
```

Start a new Codex task after installation so the skill catalog refreshes.

### Example prompts

```text
Build a traceable local search corpus from these PubMed CSV files and PDFs.
```

```text
Audit this literature RAG pipeline for missing PMID, DOI, page, and source provenance.
```

```text
Evaluate my local literature retriever with independent evidence questions.
```

```text
Freeze the literature records approved for internal training and hand them to dataflow-build-training-data.
```

### Repository layout

```text
skills/dataflow-literature-rag/
├── SKILL.md
├── agents/openai.yaml
├── references/
└── scripts/
```

The bundled scripts use only the Python standard library. The skill does not automatically install DataFlow, embedding models, vector databases, OCR tools, or scientific APIs. When a workflow needs them, it requires explaining source, destination, privacy impact, and environment changes first.

See the [DataFlow documentation](https://opendcai.github.io/DataFlow-Doc/) for DataFlow itself.

### Validate

```bash
python -m pip install pyyaml
python -m unittest discover -s tests -v
```

### License

MIT. See [LICENSE](LICENSE).
