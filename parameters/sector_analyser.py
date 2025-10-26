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
    Analyse sector trends to detect headwinds or tailwinds.

    This analyser follows a comprehensive pipeline:
    1. Identify the sector for the given ticker
    2. Collect comprehensive news (company + sector level)
    3. Scrape full content from news articles
    4. Summarize content using local LLM (Ollama/LM Studio)
    5. Analyze with OpenAI to determine final flag

    Flag Values:
    - +1: Sector experiencing tailwinds (positive trends, growth)
    - 0: No clear sector signal
    - -1: Sector experiencing headwinds (regulatory issues, declining demand)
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
        self.max_company_articles = self.sector_config.get("max_company_articles", 10)
        self.max_sector_articles = self.sector_config.get("max_sector_articles", 15)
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

            # Step 2: Collect comprehensive news
            company_news, sector_news = self._collect_comprehensive_news(
                ticker, company_name, sector_info
            )

            if not company_news and not sector_news:
                return self._create_result(
                    flag=0,
                    explanation="No news available for sector analysis",
                    evidence=[],
                )

            # Step 3: Scrape full content
            all_articles = self._scrape_full_content(company_news, sector_news)

            # Step 4: Summarize using local LLM
            summary = self._summarize_articles(all_articles, sector_info)

            # Step 5: Analyze with OpenAI to get final flag
            result = self._analyze_with_openai(summary, sector_info, ticker, detailed=detailed)

            # Create evidence from news
            evidence = self._create_evidence(company_news, sector_news)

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

    def _collect_comprehensive_news(
        self, ticker: str, company_name: Optional[str], sector_info: Dict[str, Any]
    ) -> tuple[List[NewsItem], List[NewsItem]]:
        """
        Collect comprehensive news about the company and sector.

        Args:
            ticker: Stock ticker symbol
            company_name: Company name
            sector_info: Sector information

        Returns:
            Tuple of (company_news, sector_news)
        """
        logger.info("Collecting comprehensive news...")

        # Collect company-specific news
        if self.scrape_full_content:
            company_news = self.news_collector.collect_with_full_content(
                ticker, company_name, max_articles_to_scrape=self.max_company_articles
            )
        else:
            company_news = self.news_collector.collect(ticker, company_name)

        logger.info(f"Collected {len(company_news)} company news articles")

        # Collect sector-level news
        sector_news = []
        if sector_info["sector"] != "Unknown":
            sector_news = self.news_collector.collect_sector_news(
                sector=sector_info["sector"],
                industry=sector_info.get("industry"),
                max_articles=self.max_sector_articles,
            )
            logger.info(f"Collected {len(sector_news)} sector news articles")

        return company_news, sector_news

    def _scrape_full_content(
        self, company_news: List[NewsItem], sector_news: List[NewsItem]
    ) -> Dict[str, str]:
        """
        Scrape full content from news articles.

        Args:
            company_news: Company news items
            sector_news: Sector news items

        Returns:
            Dictionary mapping article titles to their full content
        """
        if not self.scrape_full_content:
            return {}

        logger.info("Extracting full article content...")

        all_articles = {}

        # Extract full content from company news
        for item in company_news:
            if item.full_text:
                all_articles[item.title] = item.full_text
            elif item.snippet:
                all_articles[item.title] = item.snippet

        # Extract full content from sector news (scrape if needed)
        for item in sector_news[:5]:  # Limit sector news scraping
            if item.full_text:
                all_articles[item.title] = item.full_text
            else:
                # Try to scrape
                full_text = self.news_collector.fetch_article_text(item.url)
                if full_text:
                    all_articles[item.title] = full_text
                elif item.snippet:
                    all_articles[item.title] = item.snippet

        logger.info(f"Extracted content from {len(all_articles)} articles")
        return all_articles

    def _summarize_articles(
        self, articles: Dict[str, str], sector_info: Dict[str, Any]
    ) -> str:
        """
        Summarize articles using local LLM or fallback to OpenRouter.

        Args:
            articles: Dictionary of article titles to content
            sector_info: Sector information

        Returns:
            Comprehensive summary of all articles
        """
        if not articles:
            return "No article content available for summarization."

        logger.info("Summarizing articles...")

        # Combine all article content
        combined_content = "\n\n".join(
            [f"Article: {title}\n{content[:2000]}" for title, content in articles.items()]
        )

        # Try local LLM first if enabled
        if self.use_local_llm and self.local_llm and self.local_llm.is_available():
            try:
                logger.info("Using local LLM for summarization")
                summary = self.local_llm.summarize_multiple_articles(articles, max_summary_length=300)
                if summary:
                    logger.info("Successfully summarized with local LLM")
                    return summary
            except Exception as e:
                logger.warning(f"Local LLM summarization failed: {e}")

        # Fallback to OpenRouter
        logger.info("Using OpenRouter for summarization")
        try:
            summary = self.llm_client.summarize_text(combined_content[:6000], max_length=500)
            return summary
        except Exception as e:
            logger.warning(f"OpenRouter summarization failed: {e}")
            # Last resort: truncate combined content
            return combined_content[:1000]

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
            f"({sector_info.get('industry', 'N/A')} industry). "
            f"Focus on sector-level trends, government policies, demand patterns, "
            f"regulatory changes, and overall industry outlook. "
            f"Determine if the sector is experiencing tailwinds (+1), "
            f"headwinds (-1), or neutral conditions (0)."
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

    def _create_evidence(
        self, company_news: List[NewsItem], sector_news: List[NewsItem]
    ) -> List[Evidence]:
        """
        Create evidence list from news items.

        Args:
            company_news: Company news items
            sector_news: Sector news items

        Returns:
            List of Evidence objects
        """
        evidence = []

        # Add company news evidence
        for item in company_news[:3]:
            evidence.append(
                Evidence(
                    source_type="company_news",
                    source_id=item.url,
                    snippet=item.title,
                )
            )

        # Add sector news evidence
        for item in sector_news[:3]:
            evidence.append(
                Evidence(
                    source_type="sector_news",
                    source_id=item.url,
                    snippet=item.title,
                )
            )

        return evidence
