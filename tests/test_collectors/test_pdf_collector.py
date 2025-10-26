"""Tests for PDF collector."""

import pytest
from collectors.pdf_collector import PDFCollector
from core.types import Config


def test_pdf_collector_initialization(sample_config: Config):
    """Test PDF collector initialization."""
    collector = PDFCollector(sample_config)
    assert collector.technofunda_folder.name == "technofunda"


def test_search_ticker_in_pdfs(sample_config: Config, sample_pdf_document, monkeypatch):
    """Test searching for ticker in PDFs."""
    collector = PDFCollector(sample_config)

    # Mock collect_technofunda_reports to return sample document
    monkeypatch.setattr(
        collector, "collect_technofunda_reports", lambda: [sample_pdf_document]
    )

    results = collector.search_ticker_in_pdfs("XYZ", "Company XYZ")
    assert len(results) > 0
    assert results[0][0].filename == "test_report.pdf"

