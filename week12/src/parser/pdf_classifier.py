"""
PDF Classification Module for Khan & Associates.
Detects whether a PDF or page is Digital Native, Scanned Image, or Hybrid.
"""

from pathlib import Path
from typing import Dict, Any, List
import fitz  # PyMuPDF


class PDFClassifier:
    """
    Classifies PDF documents and pages into:
    - DIGITAL_NATIVE: contains machine-readable vector text layer
    - SCANNED_IMAGE: raster image with no or negligible text layer, requiring OCR
    - HYBRID_DIGITAL_SCANNED: mixed digital text with embedded scanned artifacts/stamps
    """

    def __init__(self, text_char_threshold: int = 50, raster_area_threshold: float = 0.65):
        self.text_char_threshold = text_char_threshold
        self.raster_area_threshold = raster_area_threshold

    def classify_page(self, page: fitz.Page) -> Dict[str, Any]:
        """Inspects single page text layer and image objects."""
        page_rect = page.rect
        page_area = page_rect.width * page_rect.height if (page_rect.width and page_rect.height) else 1.0

        # Extract text stats
        text = page.get_text("text").strip()
        char_count = len(text)
        word_count = len(text.split())

        # Inspect image objects
        images = page.get_images(full=True)
        image_count = len(images)
        total_image_area = 0.0

        for img_info in images:
            # bbox of image instances on the page
            xref = img_info[0]
            try:
                rects = page.get_image_rects(xref)
                for r in rects:
                    total_image_area += (r.width * r.height)
            except Exception:
                pass

        image_area_ratio = min(1.0, total_image_area / page_area) if page_area > 0 else 0.0

        # Classification heuristics
        if char_count < self.text_char_threshold and (image_count > 0 or image_area_ratio > 0.4):
            classification = "SCANNED_IMAGE"
            confidence = 0.95 if char_count == 0 else 0.85
            recommended_pipeline = "ocr_extraction"
        elif char_count >= self.text_char_threshold and image_area_ratio < 0.3:
            classification = "DIGITAL_NATIVE"
            confidence = 0.98
            recommended_pipeline = "direct_extraction"
        else:
            classification = "HYBRID_DIGITAL_SCANNED"
            confidence = 0.88
            recommended_pipeline = "hybrid_extraction"

        return {
            "page_number": page.number + 1,
            "classification": classification,
            "confidence": confidence,
            "recommended_pipeline": recommended_pipeline,
            "metrics": {
                "char_count": char_count,
                "word_count": word_count,
                "image_count": image_count,
                "image_area_ratio": round(image_area_ratio, 4),
            }
        }

    def classify_document(self, pdf_path: str | Path) -> Dict[str, Any]:
        """Classifies all pages and aggregates document-level verdict."""
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {path}")

        doc = fitz.open(str(path))
        pages_summary: List[Dict[str, Any]] = []

        scanned_pages = 0
        digital_pages = 0
        hybrid_pages = 0

        for page in doc:
            page_res = self.classify_page(page)
            pages_summary.append(page_res)
            cls = page_res["classification"]
            if cls == "SCANNED_IMAGE":
                scanned_pages += 1
            elif cls == "DIGITAL_NATIVE":
                digital_pages += 1
            else:
                hybrid_pages += 1

        total_pages = len(doc)
        doc.close()

        if scanned_pages == total_pages:
            doc_verdict = "SCANNED_IMAGE"
        elif digital_pages == total_pages:
            doc_verdict = "DIGITAL_NATIVE"
        else:
            doc_verdict = "HYBRID_DIGITAL_SCANNED"

        return {
            "file_path": str(path),
            "file_name": path.name,
            "total_pages": total_pages,
            "document_classification": doc_verdict,
            "breakdown": {
                "digital_pages": digital_pages,
                "scanned_pages": scanned_pages,
                "hybrid_pages": hybrid_pages
            },
            "pages": pages_summary
        }
