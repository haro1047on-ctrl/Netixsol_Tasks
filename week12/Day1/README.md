# Week 12 Capstone: Day 1 - Legal Document Ingestion & Understanding
**Client**: Khan & Associates

All source code, data pipelines, benchmarks, and tests for Day 1 are located in the parent `week12/` directory:
- **Corpus & Inventory**: `week12/data/corpus/` (`inventory.json`, `inventory.csv`)
- **Parsers & PDF Classifier**: `week12/src/parser/`
- **OCR & CER Evaluator**: `week12/src/ocr/` (Benchmarking 2 tools on 10 Urdu pages)
- **Structure Extractor**: `week12/src/extractor/` (Pydantic models for Statutes, Judgments, Contracts)
- **Legal-Aware Chunkers**: `week12/src/chunker/` (Fixed-size, Section-level, Parent-Child)
- **Vector DB & BM25 Indexing**: `week12/src/indexer/` (ChromaDB + rank-bm25)
- **Pipeline Runner**: `week12/src/pipeline.py`
- **Reports**:
  - `week12/docs/ocr_comparison_report.md`
  - `week12/docs/chunking_comparison_report.md`
- **Results**:
  - `week12/results/ocr_comparison.json`
  - `week12/results/chunking_comparison.json`
  - `week12/results/pipeline_summary.json`
- **Tests**: `week12/tests/` (16 automated pytest unit & integration tests)

### Quick Run
```bash
python -m week12.src.pipeline
python -m pytest week12/tests -v
```
