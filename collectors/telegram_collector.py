"""Telegram collector for fetching messages from Telegram channels."""

import os
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional
from loguru import logger

try:
    from telethon import TelegramClient
    from telethon.tl.types import Message

    TELETHON_AVAILABLE = True
except ImportError:
    TELETHON_AVAILABLE = False
    logger.warning("Telethon not available - Telegram collection will be disabled")

from core.types import TelegramMessage, Config


class TelegramCollector:
    """Collects messages from configured Telegram channels."""

    def __init__(self, config: Config):
        """Initialize the Telegram collector."""
        self.config = config
        self.channels = config.telegram.get("channels", [])
        self.lookback_days = config.telegram.get("lookback_days", 14)
        self.max_messages = config.telegram.get("max_messages", 100)
        self.cache_enabled = config.collectors.get("cache_enabled", True)
        self.cache_ttl_hours = config.collectors.get("cache_ttl_hours", 24)
        self.cache_dir = Path("data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Telegram credentials
        self.api_id = os.getenv("TELEGRAM_API_ID")
        self.api_hash = os.getenv("TELEGRAM_API_HASH")
        self.phone = os.getenv("TELEGRAM_PHONE")

        self.client: Optional[TelegramClient] = None

    async def _init_client(self) -> bool:
        """Initialize Telegram client."""
        if not TELETHON_AVAILABLE:
            logger.error("Telethon not installed")
            return False

        if not all([self.api_id, self.api_hash, self.phone]):
            logger.error("Telegram credentials not configured")
            return False

        try:
            self.client = TelegramClient("telegram_session", int(self.api_id), self.api_hash)
            await self.client.start(phone=self.phone)
            logger.info("Telegram client initialized")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Telegram client: {e}")
            return False

    def _get_cache_key(self, ticker: str, company_name: Optional[str] = None) -> str:
        """Generate cache key for Telegram queries."""
        key_str = f"telegram_{ticker}_{company_name}_{self.lookback_days}"
        return hashlib.md5(key_str.encode()).hexdigest()

    def _is_cache_valid(self, cache_file: Path) -> bool:
        """Check if cache file is still valid."""
        if not cache_file.exists():
            return False
        cache_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
        return cache_age < timedelta(hours=self.cache_ttl_hours)

    def _load_from_cache(self, cache_key: str) -> Optional[List[TelegramMessage]]:
        """Load messages from cache."""
        cache_file = self.cache_dir / f"{cache_key}.json"
        if self.cache_enabled and self._is_cache_valid(cache_file):
            try:
                with open(cache_file, "r") as f:
                    data = json.load(f)
                    logger.info(f"Loaded {len(data)} messages from cache")
                    return [TelegramMessage(**item) for item in data]
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}")
        return None

    def _save_to_cache(self, cache_key: str, items: List[TelegramMessage]) -> None:
        """Save messages to cache."""
        cache_file = self.cache_dir / f"{cache_key}.json"
        try:
            with open(cache_file, "w") as f:
                json.dump([item.model_dump(mode="json") for item in items], f, default=str)
            logger.info(f"Saved {len(items)} messages to cache")
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")

    async def collect(
        self, ticker: str, company_name: Optional[str] = None
    ) -> List[TelegramMessage]:
        """
        Collect Telegram messages mentioning the ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name for better search

        Returns:
            List of TelegramMessage objects
        """
        cache_key = self._get_cache_key(ticker, company_name)
        cached_items = self._load_from_cache(cache_key)
        if cached_items is not None:
            return cached_items

        if not await self._init_client():
            logger.warning("Telegram client not available, returning empty list")
            return []

        logger.info(f"Collecting Telegram messages for {ticker} ({company_name})")
        all_messages = []

        # Search terms
        search_terms = [ticker.lower()]
        if company_name:
            search_terms.append(company_name.lower())

        cutoff_date = datetime.now() - timedelta(days=self.lookback_days)

        for channel in self.channels:
            try:
                async for message in self.client.iter_messages(
                    channel, limit=self.max_messages
                ):
                    if not isinstance(message, Message) or not message.text:
                        continue

                    if message.date < cutoff_date:
                        break

                    # Check if any search term is in the message
                    text_lower = message.text.lower()
                    if any(term in text_lower for term in search_terms):
                        all_messages.append(
                            TelegramMessage(
                                message_id=message.id,
                                channel=channel,
                                date=message.date,
                                text=message.text,
                                permalink=f"https://t.me/{channel}/{message.id}",
                                views=message.views,
                            )
                        )
            except Exception as e:
                logger.error(f"Error collecting from channel {channel}: {e}")

        if self.cache_enabled:
            self._save_to_cache(cache_key, all_messages)

        logger.info(f"Collected {len(all_messages)} messages")
        return all_messages

    async def close(self) -> None:
        """Close the Telegram client."""
        if self.client:
            await self.client.disconnect()

