"""Integration tests for end-to-end pipeline."""

import pytest
from pathlib import Path
from datetime import datetime

from core.types import Config, TickerReport
from core.report_writer import write_csv_report, write_html_report, save_evidence
from parameters.sector_analyser import SectorAnalyser


@pytest.mark.asyncio
async def test_basic_analysis_pipeline(sample_config: Config, tmp_path: Path, monkeypatch):
    """Test basic end-to-end analysis pipeline."""
    from core.types import NewsItem

    # Create sample news
    sample_news = [
        NewsItem(
            title="Test news about growth",
            url="https://example.com",
            published_at=datetime.now(),
            source="Test Source",
            snippet="Positive growth signals in the sector",
        )
    ]

    # Create analyser
    analyser = SectorAnalyser(sample_config)

    # Mock news collector
    monkeypatch.setattr(analyser.news_collector, "collect", lambda *args: sample_news)

    # Run analysis
    result = await analyser.analyse("TEST", "Test Company")

    # Verify result structure
    assert result.parameter_name == "sector_analysis"
    assert result.flag in [-1, 0, 1]
    assert len(result.explanation) > 0
    assert len(result.explanation) <= 240


def test_report_generation(sample_config: Config, sample_parameter_result, tmp_path: Path):
    """Test CSV and HTML report generation."""
    # Create sample report
    report = TickerReport(
        ticker="TEST",
        company_name="Test Company",
        date_scored=datetime.now(),
        parameters={"test_param": sample_parameter_result},
        remarks="Test remarks",
    )

    # Generate CSV report
    csv_path = tmp_path / "test_report.csv"
    write_csv_report([report], csv_path)
    assert csv_path.exists()

    # Generate HTML report
    html_path = tmp_path / "test_report.html"
    write_html_report([report], html_path)
    assert html_path.exists()

    # Save evidence
    evidence_path = tmp_path / "test_evidence.json"
    save_evidence(report, evidence_path)
    assert evidence_path.exists()


def test_multiple_tickers_report(sample_config: Config, sample_parameter_result, tmp_path: Path):
    """Test report generation with multiple tickers."""
    reports = []
    for ticker in ["TEST1", "TEST2", "TEST3"]:
        report = TickerReport(
            ticker=ticker,
            company_name=f"Company {ticker}",
            date_scored=datetime.now(),
            parameters={"test_param": sample_parameter_result},
            remarks="Test remarks",
        )
        reports.append(report)

    # Generate reports
    csv_path = tmp_path / "multi_report.csv"
    write_csv_report(reports, csv_path)
    assert csv_path.exists()

    # Read and verify CSV has all tickers
    import pandas as pd

    df = pd.read_csv(csv_path)
    assert len(df) == 3
    assert "TEST1" in df["ticker"].values
    assert "TEST2" in df["ticker"].values
    assert "TEST3" in df["ticker"].values

