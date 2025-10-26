"""Geography expansion analyser - detects new market/geography expansion."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.news_collector import NewsCollector
from nlp.llm_clients import OpenRouterClient


class GeographyExpansionAnalyser(BaseParameter):
    """
    Detect new market/geography expansion.

    Flag Values:
    - +1: New geography expansion detected
    - 0: No expansion detected
    """

    def __init__(self, config: Config):
        """Initialize the geography expansion analyser."""
        super().__init__(config)
        self.news_collector = NewsCollector(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "geography_expansion"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse geography expansion for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with expansion analysis
        """
        logger.info(f"Analysing geography expansion for {ticker}")

        try:
            # Collect news
            news_items = self.news_collector.collect(ticker, company_name)

            if not news_items:
                return self._create_result(
                    flag=0,
                    explanation="No expansion news available",
                    evidence=[],
                
                )

            # Filter for expansion-related news
            expansion_keywords = [
                "expansion", "new market", "enters", "subsidiary", "international",
                "global", "overseas", "foreign", "export", "presence"
            ]

            expansion_news = [
                item for item in news_items
                if any(keyword in item.title.lower() or keyword in item.snippet.lower()
                       for keyword in expansion_keywords)
            ]

            if not expansion_news:
                return self._create_result(
                    flag=0,
                    explanation="No geography expansion detected",
                    evidence=[],
                
                )

            # Combine expansion news for analysis
            combined_text = "\n".join(
                [f"{item.title}: {item.snippet}" for item in expansion_news[:5]]
            )

            # Use LLM to analyze
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="Geography Expansion",
                context="Identify genuine geographic or market expansion: new countries, regions, subsidiaries",
            )

            # Force flag to be 0 or +1 (never negative for expansion)
            if result["flag"] < 0:
                result["flag"] = 0

            # Create evidence
            evidence = [
                Evidence(
                    source_type="news",
                    source_id=item.url,
                    snippet=item.title,
                )
                for item in expansion_news[:3]
            ]

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing expansion for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

