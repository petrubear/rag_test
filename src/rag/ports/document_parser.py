from __future__ import annotations

from typing import Protocol


class DocumentParser(Protocol):
    def parse_by_pages(self, filepath: str) -> list[tuple[int, str]]:
        """Parse a document and return a list of (page_number, text) tuples."""
        ...
