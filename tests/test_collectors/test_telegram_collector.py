"""Tests for Telegram collector."""

import pytest
from collectors.telegram_collector import TelegramCollector
from core.types import Config


def test_telegram_collector_initialization(sample_config: Config):
    """Test Telegram collector initialization."""
    collector = TelegramCollector(sample_config)
    assert collector.lookback_days == 14
    assert collector.max_messages == 100
    assert collector.channels == ["test_channel"]


def test_cache_key_generation(sample_config: Config):
    """Test cache key generation."""
    collector = TelegramCollector(sample_config)
    key1 = collector._get_cache_key("TICKER1", "Company A")
    key2 = collector._get_cache_key("TICKER1", "Company A")
    key3 = collector._get_cache_key("TICKER2", "Company B")

    assert key1 == key2
    assert key1 != key3

