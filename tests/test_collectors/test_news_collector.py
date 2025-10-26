"""Tests for news collector."""

import pytest
from collectors.news_collector import NewsCollector
from core.types import Config


def test_news_collector_initialization(sample_config: Config):
    """Test news collector initialization."""
    collector = NewsCollector(sample_config)
    assert collector.lookback_days == 30
    assert collector.max_articles == 50


def test_deduplicate_news(sample_config: Config, sample_news_items):
    """Test deduplication of news items."""
    collector = NewsCollector(sample_config)

    # Add duplicate
    duplicate_items = sample_news_items + [sample_news_items[0]]
    unique_items = collector._deduplicate(duplicate_items)

    assert len(unique_items) == len(sample_news_items)


def test_cache_key_generation(sample_config: Config):
    """Test cache key generation."""
    collector = NewsCollector(sample_config)
    key1 = collector._get_cache_key("TICKER1", "Company A")
    key2 = collector._get_cache_key("TICKER1", "Company A")
    key3 = collector._get_cache_key("TICKER2", "Company B")

    assert key1 == key2
    assert key1 != key3

