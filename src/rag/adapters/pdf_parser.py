from __future__ import annotations

import pymupdf


class PdfParser:
    def parse_by_pages(self, filepath: str) -> list[tuple[int, str]]:
        pages: list[tuple[int, str]] = []
        with pymupdf.open(filepath) as doc:
            for page_num, page in enumerate(doc, start=1):
                text = page.get_text()
                if text.strip():
                    pages.append((page_num, text))
        return pages
