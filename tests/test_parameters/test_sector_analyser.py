"""Tests for sector analyser."""

import pytest
from parameters.sector_analyser import SectorAnalyser
from core.types import Config


def test_sector_analyser_initialization(sample_config: Config):
    """Test sector analyser initialization."""
    analyser = SectorAnalyser(sample_config)
    assert analyser.parameter_name == "sector_analysis"


@pytest.mark.asyncio
async def test_sector_analyser_no_news(sample_config: Config, monkeypatch):
    """Test sector analyser with no news."""
    analyser = SectorAnalyser(sample_config)

    # Mock news collector to return empty list
    monkeypatch.setattr(analyser.news_collector, "collect", lambda *args: [])

    result = await analyser.analyse("TEST", "Test Company")
    assert result.flag == 0
    assert "no" in result.explanation.lower()

