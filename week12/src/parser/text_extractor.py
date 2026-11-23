"""
Text and Table Extraction Module for Khan & Associates.
Extracts structured text, paragraphs, headings, and tabular data using PyMuPDF and layout heuristics.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import fitz  # PyMuPDF


class LegalDocumentExtractor:
    """
    Extracts text, hierarchy, and tabular data from digital legal documents.
    """

    def __init__(self):
        pass

    def extract_document(self, file_path: str | Path) -> Dict[str, Any]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        if path.suffix.lower() == ".pdf":
            return self.extract_from_pdf(path)
        elif path.suffix.lower() in [".txt", ".text"]:
            return self.extract_from_text(path)
        elif path.suffix.lower() == ".json":
            return self.extract_from_json(path)
        else:
            raise ValueError(f"Unsupported format: {path.suffix}")

    def extract_from_pdf(self, pdf_path: Path) -> Dict[str, Any]:
        doc = fitz.open(str(pdf_path))
        pages_content = []
        all_tables = []
        full_text_parts = []

        for page_idx, page in enumerate(doc):
            # 1. Extract text blocks
            blocks = page.get_text("blocks")  # (x0, y0, x1, y1, text, block_no, block_type)
            page_text_blocks = []
            for b in blocks:
                b_text = b[4].strip()
                if b_text:
                    page_text_blocks.append({
                        "bbox": [round(coord, 2) for coord in b[:4]],
                        "text": b_text,
                        "block_id": b[5],
                        "type": "text" if b[6] == 0 else "image"
                    })

            page_full_text = page.get_text("text").strip()
            full_text_parts.append(page_full_text)

            # 2. Extract tables (PyMuPDF table finder)
            page_tables = []
            try:
                table_finder = page.find_tables()
                for t_idx, tab in enumerate(table_finder.tables):
                    extracted_tab = tab.extract()
                    if extracted_tab and len(extracted_tab) > 1:
                        headers = [str(c).strip() if c is not None else "" for c in extracted_tab[0]]
                        rows = []
                        for row in extracted_tab[1:]:
                            rows.append([str(c).strip() if c is not None else "" for c in row])
                        
                        markdown_tab = self._table_to_markdown(headers, rows)
                        table_data = {
                            "page": page_idx + 1,
                            "table_index": t_idx + 1,
                            "headers": headers,
                            "rows": rows,
                            "markdown": markdown_tab
                        }
                        page_tables.append(table_data)
                        all_tables.append(table_data)
            except Exception:
                pass

            pages_content.append({
                "page_number": page_idx + 1,
                "text": page_full_text,
                "blocks": page_text_blocks,
                "tables": page_tables
            })

        total_pages = len(doc)
        doc.close()

        return {
            "source_file": str(pdf_path),
            "format": "pdf",
            "total_pages": total_pages,
            "full_text": "\n\n".join(full_text_parts),
            "pages": pages_content,
            "tables": all_tables
        }

    def extract_from_text(self, txt_path: Path) -> Dict[str, Any]:
        with open(txt_path, "r", encoding="utf-8") as f:
            content = f.read()

        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        return {
            "source_file": str(txt_path),
            "format": "text",
            "total_pages": 1,
            "full_text": content,
            "paragraphs": paragraphs,
            "tables": []
        }

    def extract_from_json(self, json_path: Path) -> Dict[str, Any]:
        import json
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return {
            "source_file": str(json_path),
            "format": "json",
            "data": data
        }

    def _table_to_markdown(self, headers: List[str], rows: List[List[str]]) -> str:
        if not headers:
            return ""
        lines = []
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        for r in rows:
            # Match columns
            padded_row = r + [""] * (len(headers) - len(r))
            lines.append("| " + " | ".join(padded_row[:len(headers)]) + " |")
        return "\n".join(lines)
