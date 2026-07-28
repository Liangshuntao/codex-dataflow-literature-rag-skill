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
- 在生物信息分析与文献整理混合任务中保持清晰边界，不把原始组学对象交给 DataFlow

本技能把 DataFlow 视为可选的文档数据治理层。检索命中只能说明找到了候选证据，不代表科学结论已经成立。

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
- keeps clear boundaries in mixed bioinformatics/document tasks without sending raw omics objects through DataFlow

The skill treats DataFlow as an optional document-data governance layer. A retrieval hit identifies candidate evidence; it does not establish a scientific conclusion.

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
