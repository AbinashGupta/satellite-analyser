"""Pytest fixtures for testing."""

import pytest
from datetime import datetime
from pathlib import Path

from core.types import (
    Config,
    NewsItem,
    TelegramMessage,
    PDFDocument,
    Evidence,
    ParameterResult,
)


@pytest.fixture
def sample_config() -> Config:
    """Sample configuration for testing."""
    return Config(
        llm={
            "provider": "openrouter",
            "default_model": "openai/gpt-4o",
            "api_base": "https://openrouter.ai/api/v1",
            "fallback_to_keywords": True,
            "max_retries": 3,
            "timeout": 30,
        },
        news={
            "backends": ["google_rss"],
            "lookback_days": 30,
            "max_articles": 50,
        },
        telegram={
            "channels": ["test_channel"],
            "lookback_days": 14,
            "max_messages": 100,
        },
        pdfs={
            "technofunda_folder": "data/research/technofunda",
            "enable_rag": True,
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        },
        collectors={
            "lookback_days": 30,
            "cache_enabled": False,  # Disable cache for tests
            "cache_ttl_hours": 24,
        },
        output={
            "reports_folder": "data/reports",
            "evidence_folder": "data/evidence",
            "generate_html": True,
            "generate_csv": True,
        },
        execution={
            "parallel": False,
            "dry_run": False,
        },
    )


@pytest.fixture
def sample_news_items() -> list[NewsItem]:
    """Sample news data for testing."""
    return [
        NewsItem(
            title="Company X wins $100M order",
            url="https://example.com/news1",
            published_at=datetime.now(),
            source="Business Standard",
            snippet="Company X announced a major contract win worth $100M...",
        ),
        NewsItem(
            title="Sector sees strong growth in Q3",
            url="https://example.com/news2",
            published_at=datetime.now(),
            source="Economic Times",
            snippet="The sector reported 15% growth in Q3 driven by demand...",
        ),
        NewsItem(
            title="Company Y reports quarterly results",
            url="https://example.com/news3",
            published_at=datetime.now(),
            source="Moneycontrol",
            snippet="Company Y posted strong quarterly results with 20% YoY growth...",
        ),
    ]


@pytest.fixture
def sample_telegram_messages() -> list[TelegramMessage]:
    """Sample Telegram messages for testing."""
    return [
        TelegramMessage(
            message_id=1,
            channel="test_channel",
            date=datetime.now(),
            text="XYZ stock looking bullish, good fundamentals",
            permalink="https://t.me/test_channel/1",
            views=100,
        ),
        TelegramMessage(
            message_id=2,
            channel="test_channel",
            date=datetime.now(),
            text="XYZ announced new product launch",
            permalink="https://t.me/test_channel/2",
            views=150,
        ),
    ]


@pytest.fixture
def sample_pdf_document() -> PDFDocument:
    """Sample PDF document for testing."""
    return PDFDocument(
        filename="test_report.pdf",
        text="Stock XYZ - BUY Rating\nTarget Price: Rs 450\nCurrent Price: Rs 350\nUpside: 28%\n\nKey Points:\n- Strong order book\n- Good management\n- Expanding margins",
        num_pages=5,
        metadata={
            "author": "TechnoFunda Research",
            "title": "XYZ Stock Report",
        },
    )


@pytest.fixture
def sample_evidence() -> list[Evidence]:
    """Sample evidence for testing."""
    return [
        Evidence(
            source_type="news",
            source_id="https://example.com/news1",
            snippet="Company wins major order",
        ),
        Evidence(
            source_type="pdf",
            source_id="report.pdf",
            snippet="BUY rating with target Rs 450",
        ),
    ]


@pytest.fixture
def sample_parameter_result() -> ParameterResult:
    """Sample parameter result for testing."""
    return ParameterResult(
        parameter_name="test_parameter",
        flag=1,
        explanation="Positive signal detected based on analysis",
        evidence=[
            Evidence(
                source_type="news",
                source_id="https://example.com/news1",
                snippet="Test snippet",
            )
        ],
        confidence=0.8,
    )

