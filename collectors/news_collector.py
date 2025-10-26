"""News collector for fetching news articles from various sources."""

import os
import json
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional
import requests
import feedparser
from bs4 import BeautifulSoup
from newspaper import Article
from loguru import logger

from core.types import NewsItem, Config
from services.news_scraper import NewsContentScraper


class NewsCollector:
    """Collects news articles from various sources."""

    def __init__(self, config: Config):
        """Initialize the news collector."""
        self.config = config
        self.lookback_days = config.news.get("lookback_days", 30)
        self.max_articles = config.news.get("max_articles", 50)
        self.backends = config.news.get("backends", ["google_rss"])
        self.cache_enabled = config.collectors.get("cache_enabled", True)
        self.cache_ttl_hours = config.collectors.get("cache_ttl_hours", 24)
        self.cache_dir = Path("data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.scraper = NewsContentScraper()

    def _get_cache_key(self, ticker: str, company_name: Optional[str] = None) -> str:
        """Generate cache key for news queries."""
        key_str = f"news_{ticker}_{company_name}_{self.lookback_days}"
        return hashlib.md5(key_str.encode()).hexdigest()

    def _is_cache_valid(self, cache_file: Path) -> bool:
        """Check if cache file is still valid."""
        if not cache_file.exists():
            return False
        cache_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
        return cache_age < timedelta(hours=self.cache_ttl_hours)

    def _load_from_cache(self, cache_key: str) -> Optional[List[NewsItem]]:
        """Load news items from cache."""
        cache_file = self.cache_dir / f"{cache_key}.json"
        if self.cache_enabled and self._is_cache_valid(cache_file):
            try:
                with open(cache_file, "r") as f:
                    data = json.load(f)
                    logger.info(f"Loaded {len(data)} articles from cache")
                    return [NewsItem(**item) for item in data]
            except Exception as e:
                logger.warning(f"Failed to load cache: {e}")
        return None

    def _save_to_cache(self, cache_key: str, items: List[NewsItem]) -> None:
        """Save news items to cache."""
        cache_file = self.cache_dir / f"{cache_key}.json"
        try:
            with open(cache_file, "w") as f:
                json.dump([item.model_dump(mode="json") for item in items], f, default=str)
            logger.info(f"Saved {len(items)} articles to cache")
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")

    def collect(self, ticker: str, company_name: Optional[str] = None) -> List[NewsItem]:
        """
        Collect news articles for a given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name for better search

        Returns:
            List of NewsItem objects
        """
        cache_key = self._get_cache_key(ticker, company_name)
        cached_items = self._load_from_cache(cache_key)
        if cached_items is not None:
            return cached_items

        logger.info(f"Collecting news for {ticker} ({company_name})")
        all_items = []

        for backend in self.backends:
            try:
                if backend == "google_rss":
                    items = self._collect_google_rss(ticker, company_name)
                elif backend == "newspaper3k":
                    items = self._collect_newspaper(ticker, company_name)
                else:
                    logger.warning(f"Unknown backend: {backend}")
                    items = []
                all_items.extend(items)
            except Exception as e:
                logger.error(f"Error collecting from {backend}: {e}")

        # Remove duplicates and limit
        unique_items = self._deduplicate(all_items)
        limited_items = unique_items[: self.max_articles]

        if self.cache_enabled:
            self._save_to_cache(cache_key, limited_items)

        logger.info(f"Collected {len(limited_items)} unique articles")
        return limited_items

    def _collect_google_rss(
        self, ticker: str, company_name: Optional[str] = None
    ) -> List[NewsItem]:
        """Collect news from Google News RSS."""
        query = company_name if company_name else ticker
        url = f"https://news.google.com/rss/search?q={query}+stock&hl=en-IN&gl=IN&ceid=IN:en"

        try:
            feed = feedparser.parse(url)
            items = []
            cutoff_date = datetime.now() - timedelta(days=self.lookback_days)

            for entry in feed.entries:
                try:
                    published = datetime(*entry.published_parsed[:6])
                    if published < cutoff_date:
                        continue

                    items.append(
                        NewsItem(
                            title=entry.title,
                            url=entry.link,
                            published_at=published,
                            source=entry.get("source", {}).get("title", "Google News"),
                            snippet=BeautifulSoup(entry.summary, "html.parser").get_text(),
                        )
                    )
                except Exception as e:
                    logger.debug(f"Failed to parse entry: {e}")
                    continue

            return items
        except Exception as e:
            logger.error(f"Failed to fetch Google RSS: {e}")
            return []

    def _collect_newspaper(
        self, ticker: str, company_name: Optional[str] = None
    ) -> List[NewsItem]:
        """Collect and parse articles using newspaper3k."""
        # This is a placeholder - newspaper3k requires article URLs
        # In practice, you'd get URLs from RSS feeds and then parse them
        logger.debug("newspaper3k backend requires article URLs from other sources")
        return []

    def _deduplicate(self, items: List[NewsItem]) -> List[NewsItem]:
        """Remove duplicate articles based on URL."""
        seen_urls = set()
        unique_items = []
        for item in items:
            if item.url not in seen_urls:
                seen_urls.add(item.url)
                unique_items.append(item)
        return unique_items

    def fetch_article_text(self, url: str) -> Optional[str]:
        """
        Fetch full text of an article using newspaper3k.

        Args:
            url: Article URL

        Returns:
            Full article text or None if failed
        """
        try:
            article = Article(url)
            article.download()
            article.parse()
            return article.text
        except Exception as e:
            logger.debug(f"Failed to fetch article text from {url}: {e}")
            return None

    def collect_with_full_content(
        self, ticker: str, company_name: Optional[str] = None, max_articles_to_scrape: int = 10
    ) -> List[NewsItem]:
        """
        Collect news articles with full content scraped.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name for better search
            max_articles_to_scrape: Maximum number of articles to scrape full content

        Returns:
            List of NewsItem objects with full_text populated
        """
        # First, get the basic news items
        news_items = self.collect(ticker, company_name)

        if not news_items:
            return []

        logger.info(f"Scraping full content for up to {max_articles_to_scrape} articles")

        # Scrape full content for top articles
        articles_to_scrape = news_items[:max_articles_to_scrape]
        urls_to_scrape = [item.url for item in articles_to_scrape]

        # Scrape content
        scraped_content = self.scraper.scrape_multiple(urls_to_scrape, max_articles=max_articles_to_scrape)

        # Update news items with full content
        for item in articles_to_scrape:
            if item.url in scraped_content:
                item.full_text = scraped_content[item.url]

        logger.info(f"Successfully scraped {len(scraped_content)} articles with full content")
        return news_items

    def collect_sector_news(
        self, sector: str, industry: Optional[str] = None, max_articles: int = 20
    ) -> List[NewsItem]:
        """
        Collect news articles about a specific sector.

        Args:
            sector: Sector name (e.g., "Technology", "Healthcare")
            industry: Optional specific industry within the sector
            max_articles: Maximum number of articles to collect

        Returns:
            List of NewsItem objects about the sector
        """
        logger.info(f"Collecting sector news for {sector}")

        # Build search query
        query = f"{sector} sector"
        if industry:
            query += f" {industry}"

        # Add relevant keywords
        query += " trends market outlook"

        url = f"https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"

        try:
            feed = feedparser.parse(url)
            items = []
            cutoff_date = datetime.now() - timedelta(days=self.lookback_days)

            for entry in feed.entries[:max_articles]:
                try:
                    published = datetime(*entry.published_parsed[:6])
                    if published < cutoff_date:
                        continue

                    items.append(
                        NewsItem(
                            title=entry.title,
                            url=entry.link,
                            published_at=published,
                            source=entry.get("source", {}).get("title", "Google News"),
                            snippet=BeautifulSoup(entry.summary, "html.parser").get_text(),
                        )
                    )
                except Exception as e:
                    logger.debug(f"Failed to parse entry: {e}")
                    continue

            logger.info(f"Collected {len(items)} sector news articles")
            return items
        except Exception as e:
            logger.error(f"Failed to collect sector news: {e}")
            return []

