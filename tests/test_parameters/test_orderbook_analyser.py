"""Tests for orderbook analyser."""

import pytest
from parameters.orderbook_analyser import OrderbookAnalyser
from core.types import Config


def test_orderbook_analyser_initialization(sample_config: Config):
    """Test orderbook analyser initialization."""
    analyser = OrderbookAnalyser(sample_config)
    assert analyser.parameter_name == "orderbook_changes"


@pytest.mark.asyncio
async def test_orderbook_analyser_no_news(sample_config: Config, monkeypatch):
    """Test orderbook analyser with no news."""
    analyser = OrderbookAnalyser(sample_config)

    # Mock news collector to return empty list
    monkeypatch.setattr(analyser.news_collector, "collect", lambda *args: [])

    result = await analyser.analyse("TEST", "Test Company")
    assert result.flag == 0
    assert "no" in result.explanation.lower()

