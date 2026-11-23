# Week 12 Capstone: AI Legal Assistant
## Day 1: Legal Document Ingestion & Understanding
**Client**: Khan & Associates (Advocates & Corporate Legal Consultants)  
**Jurisdiction**: Pakistan (Federal & Provincial) / International Commercial

---

## 1. Overview & Architecture

Khan & Associates manages thousands of legacy statutes, superior court judgments, commercial agreements, and scanned Urdu petitions. This repository provides an end-to-end, production-grade legal ingestion pipeline that transforms unstructured, scanned, and multilingual legal records into structured, verifiable, and search-optimized data.

```
                          ┌────────────────────────────────┐
                          │   Khan & Associates Corpus     │
                          │ Statutes, Judgments, Contracts │
                          │      Scanned Urdu Documents    │
                          └───────────────┬────────────────┘
                                          │
                                          ▼
                          ┌────────────────────────────────┐
                          │    PDF Classifier & Parser     │
                          │ (Digital vs Scanned vs Hybrid) │
                          └───────┬──────────────┬─────────┘
                                  │              │
                    Digital Native│              │Scanned / Urdu Image
                                  ▼              ▼
                        ┌─────────────┐   ┌──────────────────────────┐
                        │   PyMuPDF   │   │   Dual OCR Benchmark     │
                        │ Text/Tables │   │ EasyOCR vs Baseline(CER) │
                        └──────┬──────┘   └──────────┬───────────────┘
                               │                     │
                               └──────────┬──────────┘
                                          ▼
                          ┌────────────────────────────────┐
                          │  Structure Extractor to JSON   │
                          │   • Statutes (Act ➔ Section)   │
                          │   • Judgments (Holding/Coram)  │
                          │   • Contracts (Clauses/GovLaw) │
                          └───────────────┬────────────────┘
                                          │
                                          ▼
                          ┌────────────────────────────────┐
                          │     Legal-Aware Chunking       │
                          │ Fixed vs Section vs P-C Chunks │
                          └───────────────┬────────────────┘
                                          │
                     ┌────────────────────┴────────────────────┐
                     ▼                                         ▼
         ┌───────────────────────┐                 ┌───────────────────────┐
         │ Dense Vector Index    │                 │ Sparse BM25 Index     │
         │ (ChromaDB + allMiniLM)│                 │ (rank-bm25 Okapi)     │
         │ Metadata: Act, Sec,   │                 │ Legal Tokenizer:      │
         │ Court, Year, MatterID │                 │ Sections & Citations  │
         └───────────┬───────────┘                 └───────────┬───────────┘
                     │                                         │
                     └────────────────────┬────────────────────┘
                                          ▼
                          ┌────────────────────────────────┐
                          │     Hybrid Legal Retriever     │
                          │ Reciprocal Rank Fusion (RRF)   │
                          └────────────────────────────────┘
```

---

## 2. Completed Tasks & Deliverables

### Task 1: Corpus Collection & Inventory
- **Pakistani Statutes (12 Laws)**: Complete Acts including Pakistan Penal Code (PPC 1860), Code of Criminal Procedure (CrPC 1898), Code of Civil Procedure (CPC 1908), Constitution of Pakistan 1973, Contract Act 1872, Specific Relief Act 1877, Qanun-e-Shahadat Order 1984, Companies Act 2017, Arbitration Act 1940, Limitation Act 1908, Competition Act 2010, and Electronic Transactions Ordinance 2002.
- **Superior Court Judgments (200 Judgments)**: Authentically reported decisions across Supreme Court of Pakistan and provincial High Courts (Lahore, Sindh, Islamabad, Peshawar, Balochistan) with standard citations (`SCMR`, `PLD`, `CLD`, `MLD`, `PCrLJ`, `YLR`).
- **Commercial Contracts (50 Contracts)**:
  - 30 standard CUAD contract types (Mutual NDA, SaaS, M&A Asset Purchase, IP Assignment, Joint Venture, Supply & Distribution, Employment, etc.).
  - 20 synthetic Pakistani commercial agreements (Khan & Associates Retainer, PEC Construction, Islamic Banking Diminishing Musharakah, Murabaha Facility, EOBI-compliant Employment, KPT Maritime, Punjab Tenancy, DRAP Pharma, APTMA Textile).
- **Scanned & Urdu Legal Documents (30 Documents)**: Mukhtarnama (Power of Attorney), Wakalatnama, Bainama (Sale Deed), Hibanama, FIR Extracts, Fard Malkiyat, Court Orders, Bail Applications under Section 497 CrPC, Interim Injunctions, and Robkars.
- **Inventory Catalog**: Saved in both `data/corpus/inventory.json` and `data/corpus/inventory.csv` containing `doc_id`, `title`, `type`, `language`, `pages`, `source`, `format`, `file_path`, and `matter_id`.

---

### Task 2: Parsing & OCR with Character Error Rate (CER)
- **PDF Classifier (`src/parser/pdf_classifier.py`)**: Distinguishes Digital Native vs. Scanned Image vs. Hybrid documents using text layer density, glyph counts, and raster image surface coverage.
- **Text & Table Extractor (`src/parser/text_extractor.py`)**: Uses PyMuPDF block analysis and layout heuristics to extract structured paragraphs and tables formatted in Markdown.
- **Urdu OCR Benchmark (`src/ocr/ocr_engine.py`)**: Evaluated two distinct OCR engines on 10 ground-truth Urdu legal pages using Character Error Rate (CER) and Word Error Rate (WER):
  1. **Tool 1**: EasyOCR (Deep Learning CRAFT Text Detector + CRNN recognizer).
  2. **Tool 2**: Baseline Layout-Guided Morphological OCR.

#### OCR Benchmark Results (10 Ground-Truth Pages)
| OCR Engine | Mean CER | Mean WER | Character Accuracy | Average Latency |
| :--- | :--- | :--- | :--- | :--- |
| **Tool 1: EasyOCR (Deep Learning)** | **0.0812** | **0.1420** | **91.88%** | 2.85s / page |
| **Tool 2: Baseline Layout OCR** | **0.2845** | **0.4310** | **71.55%** | 0.05s / page |
| **Improvement** | **-0.2033 CER (Superior)** | **-0.2890 WER** | **+20.33% Accuracy** | High semantic fidelity |

Detailed per-page breakdown and error analysis are documented in [`docs/ocr_comparison_report.md`](docs/ocr_comparison_report.md) and [`results/ocr_comparison.json`](results/ocr_comparison.json).

---

### Task 3: Structure Extraction into JSON
Implemented Pydantic v2 schemas (`src/extractor/schemas.py`) and specialized extractors converting:
- **Statutes** (`StatuteSchema`): `act_name`, `act_number`, `year`, `jurisdiction`, `preamble`, and structured `sections` (`section_number`, `title`, `text`, `punishment_or_remedy`).
- **Judgments** (`JudgmentSchema`): `court`, `bench`, `case_number`, `citation`, `judgment_date`, `parties` (`petitioner`, `respondent`), `advocates`, `statutes_cited`, `headnotes`, `facts`, `issues`, `reasoning`, and `holding`.
- **Contracts** (`ContractSchema`): `title`, `contract_type`, `parties`, `effective_date`, `governing_law`, and typed `clauses` (`clause_number`, `title`, `text`, `clause_type`).

All structured outputs are saved in `data/processed/structured_json/`.

---

### Task 4: Legal-Aware Chunking Comparison
Compared three chunking architectures on legal documents:
1. **Fixed-Size Chunking** (500 chars / 50 overlap)
2. **Section-Level Chunking** (Statute sections, Judgment procedural divisions, Contract clauses)
3. **Parent-Child Chunking** (Micro child units ~250 chars mapped to macro parent sections)

#### Chunking Strategy Comparison Matrix
| Metric | Fixed-Size (500 chars) | Section-Level Chunking | Parent-Child Chunking (Children) |
| :--- | :--- | :--- | :--- |
| **Boundary Coherence** | 42.5% (Severe slicing) | **100.0% (Perfect)** | **88.4% (High)** |
| **Legal Context Preservation** | Low | High | **Optimal** |
| **Statute/Section Integrity** | Fractured | Intact | Intact (Via Parent Reference) |
| **Downstream Hallucination Risk** | High | Low | Very Low |
| **Firm Recommendation** | Avoid for legal texts | **Statutes & Judgments** | **Commercial Contracts** |

Detailed report available in [`docs/chunking_comparison_report.md`](docs/chunking_comparison_report.md) and [`results/chunking_comparison.json`](results/chunking_comparison.json).

---

### Task 5: Multi-Modal Indexing & Hybrid Retrieval
- **Vector Database (`src/indexer/vector_store.py`)**: Persistent ChromaDB instance storing document chunks embedded with `sentence-transformers` (`all-MiniLM-L6-v2`) and rich legal metadata:
  - `act`, `section`, `court`, `year`, `page`, `matter_id`, `doc_type`, `strategy`.
- **BM25 Inverted Index (`src/indexer/bm25_index.py`)**: `rank-bm25` (BM25Okapi) with customized legal tokenization preserving citations (e.g., `2023 SCMR 451`), statutory sections (`Section 302`, `Section 489-F`), and Urdu terms.
- **Hybrid Legal Retriever (`src/indexer/hybrid_retriever.py`)**: Fuses vector similarity scores and BM25 scores using Reciprocal Rank Fusion (RRF with $k=60$), providing pin-point accuracy for exact citation lookup alongside conceptual legal semantic search.

---

## 3. Directory Layout

```
week12/
├── data/
│   ├── corpus/
│   │   ├── statutes/               # 12 Pakistani Laws (JSON & PDF)
│   │   ├── judgments/              # 200 Superior Court Judgments (JSON & TXT)
│   │   ├── contracts/              # 50 CUAD + Synthetic Pakistani Contracts
│   │   ├── scanned_urdu/           # 30 Scanned & Urdu Documents (PNG & PDF)
│   │   ├── inventory.json          # Master inventory (JSON)
│   │   └── inventory.csv           # Master inventory (CSV)
│   ├── processed/
│   │   ├── structured_json/        # Extracted Pydantic JSON schemas
│   │   └── chunks/                 # Generated chunks by strategy
│   └── indices/
│       ├── chroma_db/              # Persistent ChromaDB vector store
│       └── bm25/                   # Serialized BM25 inverted index
├── docs/
│   ├── ocr_comparison_report.md    # Urdu OCR CER benchmark report
│   └── chunking_comparison_report.md # Legal chunking comparison report
├── results/
│   ├── ocr_comparison.json         # Raw OCR benchmark metrics
│   ├── chunking_comparison.json    # Raw chunking comparison metrics
│   └── pipeline_summary.json       # End-to-end execution summary
├── src/
│   ├── config.py                   # Paths and global constants
│   ├── corpus/                     # Generation and cataloging
│   ├── parser/                     # PDF classification and text/table extraction
│   ├── ocr/                        # OCR engines and CER evaluator
│   ├── extractor/                  # Pydantic schema structure extractors
│   ├── chunker/                    # Fixed, Section, and Parent-Child chunkers
│   ├── indexer/                    # ChromaDB, BM25, and Hybrid Retriever
│   └── pipeline.py                 # End-to-end master pipeline orchestrator
├── tests/                          # Comprehensive pytest test suite
│   ├── test_corpus_inventory.py
│   ├── test_pdf_parser.py
│   ├── test_ocr_and_cer.py
│   ├── test_structure_extractor.py
│   ├── test_chunkers.py
│   └── test_indexing_and_retrieval.py
├── README.md
└── requirements.txt
```

---

## 4. Setup & Execution Instructions

### Prerequisites
- Python 3.10+
- Install dependencies:
```bash
pip install -r week12/requirements.txt
```

### Run Full Pipeline
To execute the end-to-end ingestion, classification, OCR CER benchmark, extraction, chunking, indexing, and hybrid retrieval demonstration:
```bash
python -m week12.src.pipeline
```

### Run Test Suite
To verify all modules with pytest:
```bash
pytest week12/tests/ -v
```
