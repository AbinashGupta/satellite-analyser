"""Sector analyser - detects sector headwinds or tailwinds with comprehensive analysis."""

from typing import Optional, Dict, Any, List
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence, NewsItem
from collectors.news_collector import NewsCollector
from nlp.llm_clients import OpenRouterClient
from nlp.local_llm_client import LocalLLMClient
from services.sector_identifier import SectorIdentifier


class SectorAnalyser(BaseParameter):
    """
    Analyse sector trends to detect headwinds or tailwinds from an Indian investor's perspective.

    This analyser follows a comprehensive pipeline:
    1. Identify the sector for the given ticker
    2. Collect ONLY sector-level news focused on India and Indian markets
       - Includes Indian sector news and global news affecting Indian markets
       - Filters for India-specific context (NSE, BSE, RBI, SEBI, etc.)
    3. Scrape full content from sector news articles
    4. Summarize each article individually (max 200 words each)
    5. Analyze with OpenAI to determine final flag from Indian investor perspective

    Flag Values:
    - +1: Sector experiencing tailwinds (positive trends, growth) in India
    - 0: No clear sector signal
    - -1: Sector experiencing headwinds (regulatory issues, declining demand) in India
    
    Note: 
    - This analyser focuses purely on sector-level trends and does NOT
      analyze company-specific news. Company analysis should be done by other parameters.
    - All analysis is done from the perspective of an Indian stock market investor.
    - Considers Indian government policies, RBI policies, SEBI regulations, and domestic market conditions.
    """

    def __init__(self, config: Config):
        """Initialize the sector analyser."""
        super().__init__(config)
        self.news_collector = NewsCollector(config)
        self.llm_client = OpenRouterClient(config)
        self.sector_identifier = SectorIdentifier()

        # Initialize local LLM if enabled
        self.local_llm = None
        if config.local_llm.get("enabled", False):
            try:
                self.local_llm = LocalLLMClient(
                    provider=config.local_llm.get("provider", "ollama"),
                    base_url=config.local_llm.get("base_url"),
                    model=config.local_llm.get("model"),
                )
                if not self.local_llm.is_available():
                    logger.warning("Local LLM not available, will use OpenRouter for summarization")
                    if not config.local_llm.get("fallback_to_openrouter", True):
                        self.local_llm = None
            except Exception as e:
                logger.warning(f"Failed to initialize local LLM: {e}")
                self.local_llm = None

        # Get configuration
        self.sector_config = config.sector_analysis if hasattr(config, 'sector_analysis') else {}
        self.max_sector_articles = self.sector_config.get("max_sector_articles", 20)
        self.scrape_full_content = self.sector_config.get("scrape_full_content", True)
        self.use_local_llm = self.sector_config.get("use_local_llm_for_summary", True)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "sector_analysis"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse sector trends for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with sector analysis
        """
        logger.info(f"Starting comprehensive sector analysis for {ticker}")

        try:
            # Step 1: Identify the sector
            sector_info = self._identify_sector(ticker)
            logger.info(f"Identified sector: {sector_info['sector']} / {sector_info['industry']}")

            # Step 2: Collect ONLY sector-level news (no company-specific news)
            sector_news = self._collect_sector_news(sector_info)

            if not sector_news:
                return self._create_result(
                    flag=0,
                    explanation="No sector news available for analysis",
                    evidence=[],
                )

            # Step 3: Scrape full content from sector news
            all_articles = self._scrape_sector_content(sector_news)

            # Step 4: Summarize using local LLM
            summary = self._summarize_articles(all_articles, sector_info)

            # Step 5: Analyze with OpenAI to get final flag
            result = self._analyze_with_openai(summary, sector_info, ticker, detailed=detailed)

            # Create evidence from sector news only
            evidence = self._create_evidence_from_sector(sector_news)

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence"),
                detailed=detailed,
            )

        except Exception as e:
            logger.error(f"Error analysing sector for {ticker}: {e}", exc_info=True)
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                detailed=detailed,
            )

    def _identify_sector(self, ticker: str) -> Dict[str, Any]:
        """
        Identify the sector for the given ticker.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dictionary with sector information
        """
        sector_info = self.sector_identifier.identify_sector(ticker)
        logger.info(
            f"Sector identification: {sector_info['sector']} / {sector_info['industry']} "
            f"(source: {sector_info['source']})"
        )
        return sector_info

    def _collect_sector_news(self, sector_info: Dict[str, Any]) -> List[NewsItem]:
        """
        Collect ONLY sector-level news (no company-specific news).

        Args:
            sector_info: Sector information

        Returns:
            List of sector news items
        """
        logger.info("Collecting sector-level news only...")
        logger.debug(f"Sector info: {sector_info}")

        # Collect sector-level news only
        sector_news = []
        sector = sector_info.get("sector", "Unknown")
        industry = sector_info.get("industry", "Unknown")
        
        if sector != "Unknown" and sector:
            try:
                sector_news = self.news_collector.collect_sector_news(
                    sector=sector,
                    industry=industry if industry != "Unknown" else None,
                    max_articles=self.max_sector_articles,
                )
                logger.info(f"Collected {len(sector_news)} sector news articles")
                if len(sector_news) == 0:
                    logger.warning(f"No sector news found for sector: {sector}, industry: {industry}")
            except Exception as e:
                logger.error(f"Error collecting sector news: {e}", exc_info=True)
        else:
            logger.warning(f"Cannot collect sector news - sector is '{sector}' (must not be 'Unknown' or empty)")

        return sector_news

    def _scrape_sector_content(self, sector_news: List[NewsItem]) -> Dict[str, str]:
        """
        Scrape full content from sector news articles only using comprehensive scraper.

        Args:
            sector_news: Sector news items

        Returns:
            Dictionary mapping article titles to their full content
        """
        if not self.scrape_full_content:
            # If scraping disabled, just use snippets
            return {item.title: item.snippet for item in sector_news if item.snippet}

        logger.info(f"Scraping full content from {len(sector_news)} sector news articles...")

        all_articles = {}

        # First, check which articles already have full_text
        articles_to_scrape = []
        for item in sector_news[:self.max_sector_articles]:
            if item.full_text:
                all_articles[item.title] = item.full_text
                logger.debug(f"Using existing full_text for: {item.title[:50]}")
            else:
                articles_to_scrape.append(item)

        # Use comprehensive scraper for articles that need scraping
        if articles_to_scrape:
            urls_to_scrape = [item.url for item in articles_to_scrape]
            logger.info(f"Scraping {len(urls_to_scrape)} articles using comprehensive scraper...")
            
            # Use the scraper service for comprehensive scraping
            scraped_content = self.news_collector.scraper.scrape_multiple(
                urls_to_scrape, 
                max_articles=len(urls_to_scrape)
            )

            # Update articles with scraped content
            for item in articles_to_scrape:
                if item.url in scraped_content:
                    full_text = scraped_content[item.url]
                    if full_text and len(full_text) > 100:  # Ensure we got substantial content
                        all_articles[item.title] = full_text
                        logger.debug(f"Successfully scraped {len(full_text)} chars for: {item.title[:50]}")
                    else:
                        # Fallback to snippet if scraping didn't work well
                        if item.snippet:
                            all_articles[item.title] = item.snippet
                            logger.debug(f"Using snippet for: {item.title[:50]} (scraping returned insufficient content)")
                elif item.snippet:
                    # Fallback to snippet if scraping failed
                    all_articles[item.title] = item.snippet
                    logger.debug(f"Using snippet for: {item.title[:50]} (scraping failed)")

        logger.info(f"Extracted content from {len(all_articles)} sector articles (total chars: {sum(len(v) for v in all_articles.values())})")
        return all_articles

    def _summarize_articles(
        self, articles: Dict[str, str], sector_info: Dict[str, Any]
    ) -> str:
        """
        Summarize articles - each article individually to max 200 words, then combine.

        Args:
            articles: Dictionary of article titles to content
            sector_info: Sector information

        Returns:
            Comprehensive summary combining all article summaries
        """
        if not articles:
            return "No article content available for summarization."

        logger.info(f"Summarizing {len(articles)} articles individually (max 200 words each)...")

        article_summaries = []

        # Summarize each article individually
        for title, content in articles.items():
            if not content or len(content.strip()) < 50:
                logger.warning(f"Skipping article '{title[:50]}...' - insufficient content")
                continue

            logger.debug(f"Summarizing article: {title[:50]}... ({len(content)} chars)")

            # Try local LLM first if enabled
            summary = None
            if self.use_local_llm and self.local_llm and self.local_llm.is_available():
                try:
                    summary = self.local_llm.summarize_text(content, max_length=200)
                except Exception as e:
                    logger.debug(f"Local LLM summarization failed for article: {e}")

            # Fallback to OpenRouter
            if not summary:
                try:
                    # Limit content to reasonable size for summarization (first 5000 chars)
                    content_preview = content[:5000] if len(content) > 5000 else content
                    # Note: summarize_text already has India-focused prompts via system message
                    summary = self.llm_client.summarize_text(content_preview, max_length=200)
                except Exception as e:
                    logger.warning(f"OpenRouter summarization failed for article: {e}")
                    # Last resort: use first 200 words of content
                    words = content.split()[:200]
                    summary = " ".join(words) + "..."

            if summary:
                article_summaries.append(f"**{title}**\n{summary}\n")
                logger.debug(f"Summarized article '{title[:50]}...' to {len(summary)} chars")

        if not article_summaries:
            logger.warning("No articles were successfully summarized")
            return "No articles could be summarized for analysis."

        # Combine all article summaries
        combined_summary = "\n\n".join(article_summaries)
        logger.info(f"Combined {len(article_summaries)} article summaries ({len(combined_summary)} total chars)")

        return combined_summary

    def _analyze_with_openai(
        self, summary: str, sector_info: Dict[str, Any], ticker: str, detailed: bool = False
    ) -> Dict[str, Any]:
        """
        Analyze the summary with OpenAI to determine the final flag.

        Args:
            summary: Summarized news content
            sector_info: Sector information
            ticker: Stock ticker

        Returns:
            Dictionary with flag, explanation, and confidence
        """
        logger.info("Analyzing with OpenAI to determine final flag...")

        context = (
            f"Analyzing {ticker} in the {sector_info['sector']} sector "
            f"({sector_info.get('industry', 'N/A')} industry) from the perspective of an Indian stock market investor. "
            f"Focus on: sector-level trends in India, Indian government policies, domestic demand patterns, "
            f"regulatory changes affecting Indian markets, RBI policies, SEBI regulations, "
            f"and overall industry outlook in the Indian context. "
            f"Also consider global news that impacts the Indian sector (e.g., international commodity prices, "
            f"global supply chain issues, foreign investment trends). "
            f"Determine if the sector is experiencing tailwinds (+1), "
            f"headwinds (-1), or neutral conditions (0) from an Indian investor's perspective."
        )

        result = self.llm_client.extract_flag_with_reasoning(
            text=summary,
            parameter_name="Sector Analysis",
            context=context,
            detailed=detailed,
        )

        # Prepend sector information to the explanation
        sector_prefix = f"**Sector: {sector_info['sector']}"
        if sector_info.get('industry') and sector_info['industry'] != 'N/A':
            sector_prefix += f" / {sector_info['industry']}"
        sector_prefix += "**\n\n"
        
        result['explanation'] = sector_prefix + result['explanation']

        logger.info(f"OpenAI analysis complete: Flag={result['flag']}, Explanation={result['explanation'][:50]}...")
        return result

    def _create_evidence_from_sector(self, sector_news: List[NewsItem]) -> List[Evidence]:
        """
        Create evidence list from sector news items only.

        Args:
            sector_news: Sector news items

        Returns:
            List of Evidence objects
        """
        evidence = []

        # Add sector news evidence (top 5 articles)
        for item in sector_news[:5]:
            evidence.append(
                Evidence(
                    source_type="sector_news",
                    source_id=item.url,
                    snippet=item.title,
                )
            )

        return evidence
