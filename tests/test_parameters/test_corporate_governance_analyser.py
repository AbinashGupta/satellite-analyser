"""Tests for corporate governance analyser."""

import pytest
from parameters.corporate_governance_analyser import CorporateGovernanceAnalyser
from core.types import Config


def test_governance_analyser_initialization(sample_config: Config):
    """Test governance analyser initialization."""
    analyser = CorporateGovernanceAnalyser(sample_config)
    assert analyser.parameter_name == "corporate_governance"


@pytest.mark.asyncio
async def test_governance_analyser_no_news(sample_config: Config, monkeypatch):
    """Test governance analyser with no news."""
    analyser = CorporateGovernanceAnalyser(sample_config)

    # Mock news collector to return empty list
    monkeypatch.setattr(analyser.news_collector, "collect", lambda *args: [])

    result = await analyser.analyse("TEST", "Test Company")
    assert result.flag == 0
    assert "no" in result.explanation.lower()


@pytest.mark.asyncio
async def test_governance_analyser_flag_constraint(sample_config: Config, monkeypatch):
    """Test that governance analyser never returns positive flag."""
    analyser = CorporateGovernanceAnalyser(sample_config)

    # Mock to return news and LLM result with positive flag
    from core.types import NewsItem
    from datetime import datetime

    sample_news = [
        NewsItem(
            title="SEBI investigation announced",
            url="https://example.com",
            published_at=datetime.now(),
            source="Test",
            snippet="Investigation started",
        )
    ]

    monkeypatch.setattr(analyser.news_collector, "collect", lambda *args: sample_news)
    monkeypatch.setattr(
        analyser.llm_client,
        "extract_flag_with_reasoning",
        lambda *args, **kwargs: {"flag": 1, "explanation": "Test", "confidence": 0.8},
    )

    result = await analyser.analyse("TEST", "Test Company")
    # Should be forced to 0 or -1, never positive
    assert result.flag <= 0

