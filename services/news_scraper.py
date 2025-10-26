"""Service to scrape full content from news article URLs."""

import requests
from typing import Optional
from newspaper import Article
from bs4 import BeautifulSoup
from loguru import logger
import time
from urllib.parse import urlparse, parse_qs


class NewsContentScraper:
    """Scrapes full content from news article URLs."""

    def __init__(self, timeout: int = 10, retry_attempts: int = 2):
        """
        Initialize the news content scraper.

        Args:
            timeout: Request timeout in seconds
            retry_attempts: Number of retry attempts for failed requests
        """
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def scrape_article(self, url: str) -> Optional[str]:
        """
        Scrape full content from a news article URL.

        Args:
            url: Article URL

        Returns:
            Full article text or None if scraping failed
        """
        logger.debug(f"Scraping article: {url}")

        # Resolve Google News redirect URLs to actual URLs
        url = self._resolve_google_news_url(url)
        if not url:
            return None

        # Try newspaper3k first (best for news articles)
        content = self._scrape_with_newspaper(url)
        if content:
            return content

        # Fallback to BeautifulSoup for simpler extraction
        content = self._scrape_with_beautifulsoup(url)
        if content:
            return content

        logger.warning(f"Failed to scrape article: {url}")
        return None

    def _resolve_google_news_url(self, url: str) -> Optional[str]:
        """
        Resolve Google News redirect URL to actual article URL.

        Args:
            url: Potentially a Google News redirect URL

        Returns:
            Actual article URL or None if resolution failed
        """
        # Check if it's a Google News URL
        if "news.google.com" not in url:
            return url

        try:
            # Use GET instead of HEAD to ensure redirects work properly
            # Google News requires a full GET request to resolve redirects
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                allow_redirects=True,
                stream=True  # Don't download full content, just get headers
            )
            
            # Close the connection immediately after getting the URL
            response.close()
            
            actual_url = response.url
            
            # Check if we actually resolved to a different domain
            if actual_url and "news.google.com" not in actual_url:
                logger.debug(f"Resolved Google News URL to: {urlparse(actual_url).netloc}")
                return actual_url
            else:
                logger.debug(f"Failed to resolve Google News URL (still at google.com)")
                return None
                
        except Exception as e:
            logger.debug(f"Failed to resolve Google News URL: {e}")
            return None

    def _scrape_with_newspaper(self, url: str) -> Optional[str]:
        """
        Scrape article using newspaper3k library.

        Args:
            url: Article URL

        Returns:
            Article text or None
        """
        for attempt in range(self.retry_attempts):
            try:
                article = Article(url)
                article.download()
                article.parse()

                if article.text and len(article.text) > 100:
                    logger.debug(f"Successfully scraped with newspaper3k: {len(article.text)} chars")
                    return article.text

            except Exception as e:
                logger.debug(f"newspaper3k attempt {attempt + 1} failed: {e}")
                if attempt < self.retry_attempts - 1:
                    time.sleep(1)

        return None

    def _scrape_with_beautifulsoup(self, url: str) -> Optional[str]:
        """
        Scrape article using BeautifulSoup as fallback.

        Args:
            url: Article URL

        Returns:
            Article text or None
        """
        for attempt in range(self.retry_attempts):
            try:
                response = requests.get(
                    url, headers=self.headers, timeout=self.timeout
                )
                response.raise_for_status()

                soup = BeautifulSoup(response.content, "html.parser")

                # Remove script and style elements
                for script in soup(["script", "style", "nav", "header", "footer"]):
                    script.decompose()

                # Try common article content selectors
                content = None
                selectors = [
                    "article",
                    '[class*="article-content"]',
                    '[class*="article-body"]',
                    '[class*="post-content"]',
                    '[class*="entry-content"]',
                    "main",
                ]

                for selector in selectors:
                    elements = soup.select(selector)
                    if elements:
                        content = " ".join([elem.get_text(strip=True) for elem in elements])
                        if len(content) > 100:
                            break

                # Fallback: get all paragraph text
                if not content or len(content) < 100:
                    paragraphs = soup.find_all("p")
                    content = " ".join([p.get_text(strip=True) for p in paragraphs])

                if content and len(content) > 100:
                    logger.debug(f"Successfully scraped with BeautifulSoup: {len(content)} chars")
                    return content

            except Exception as e:
                logger.debug(f"BeautifulSoup attempt {attempt + 1} failed: {e}")
                if attempt < self.retry_attempts - 1:
                    time.sleep(1)

        return None

    def scrape_multiple(self, urls: list[str], max_articles: int = 10) -> dict[str, str]:
        """
        Scrape multiple articles with rate limiting.

        Args:
            urls: List of article URLs
            max_articles: Maximum number of articles to scrape

        Returns:
            Dictionary mapping URLs to their content
        """
        results = {}
        scraped_count = 0

        for url in urls:
            if scraped_count >= max_articles:
                break

            content = self.scrape_article(url)
            if content:
                results[url] = content
                scraped_count += 1

            # Rate limiting
            time.sleep(0.5)

        logger.info(f"Successfully scraped {len(results)} out of {len(urls)} articles")
        return results


