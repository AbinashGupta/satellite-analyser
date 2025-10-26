"""PDF collector for extracting text from PDF research reports."""

import os
from pathlib import Path
from typing import List, Optional
from loguru import logger

try:
    import fitz  # PyMuPDF

    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    logger.warning("PyMuPDF not available - PDF collection will be disabled")

from core.types import PDFDocument, Config


class PDFCollector:
    """Collects and parses PDF documents."""

    def __init__(self, config: Config):
        """Initialize the PDF collector."""
        self.config = config
        self.technofunda_folder = Path(config.pdfs.get("technofunda_folder", "data/research/technofunda"))
        self.technofunda_folder.mkdir(parents=True, exist_ok=True)

    def collect_technofunda_reports(self) -> List[PDFDocument]:
        """
        Collect all TechnoFunda research reports from the configured folder.

        Returns:
            List of PDFDocument objects
        """
        if not PYMUPDF_AVAILABLE:
            logger.error("PyMuPDF not installed - cannot extract PDF text")
            return []

        logger.info(f"Scanning for PDFs in {self.technofunda_folder}")
        pdf_files = list(self.technofunda_folder.glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files")

        documents = []
        for pdf_file in pdf_files:
            try:
                doc = self.extract_text(pdf_file)
                if doc:
                    documents.append(doc)
            except Exception as e:
                logger.error(f"Failed to process {pdf_file}: {e}")

        return documents

    def extract_text(self, pdf_path: Path) -> Optional[PDFDocument]:
        """
        Extract text from a PDF file.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            PDFDocument object or None if failed
        """
        if not PYMUPDF_AVAILABLE:
            logger.error("PyMuPDF not installed")
            return None

        try:
            doc = fitz.open(pdf_path)
            text_parts = []

            for page_num in range(len(doc)):
                page = doc[page_num]
                text_parts.append(page.get_text())

            full_text = "\n".join(text_parts)

            # Extract metadata
            metadata = {
                "author": doc.metadata.get("author", ""),
                "title": doc.metadata.get("title", ""),
                "subject": doc.metadata.get("subject", ""),
                "creator": doc.metadata.get("creator", ""),
                "producer": doc.metadata.get("producer", ""),
                "creation_date": doc.metadata.get("creationDate", ""),
            }

            doc.close()

            return PDFDocument(
                filename=pdf_path.name,
                text=full_text,
                num_pages=len(doc),
                metadata=metadata,
            )

        except Exception as e:
            logger.error(f"Failed to extract text from {pdf_path}: {e}")
            return None

    def search_ticker_in_pdfs(
        self, ticker: str, company_name: Optional[str] = None
    ) -> List[tuple[PDFDocument, List[str]]]:
        """
        Search for ticker mentions in all PDF documents.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            List of tuples (PDFDocument, list of matching snippets)
        """
        documents = self.collect_technofunda_reports()
        results = []

        search_terms = [ticker.upper(), ticker.lower()]
        if company_name:
            search_terms.append(company_name)

        for doc in documents:
            snippets = []
            lines = doc.text.split("\n")

            for i, line in enumerate(lines):
                if any(term in line for term in search_terms):
                    # Get context (line before and after)
                    start = max(0, i - 1)
                    end = min(len(lines), i + 2)
                    snippet = " ".join(lines[start:end])
                    snippets.append(snippet.strip())

            if snippets:
                results.append((doc, snippets))

        logger.info(f"Found {len(results)} PDFs mentioning {ticker}")
        return results

