"""Recent results analyser - analyses most recent quarterly results."""

from typing import Optional
from datetime import datetime, timedelta
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.news_collector import NewsCollector
from collectors.earnings_collector import EarningsCollector
from nlp.llm_clients import OpenRouterClient


class RecentResultsAnalyser(BaseParameter):
    """
    Analyse the most recent quarterly results.

    Flag Values:
    - +1: Good results (revenue growth, profit growth, beat estimates)
    - 0: No recent results or neutral results
    - -1: Bad results (revenue decline, losses, miss estimates)
    """

    def __init__(self, config: Config):
        """Initialize the recent results analyser."""
        super().__init__(config)
        self.news_collector = NewsCollector(config)
        self.earnings_collector = EarningsCollector(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "recent_results"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse recent quarterly results for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with results analysis
        """
        logger.info(f"Analysing recent results for {ticker}")

        try:
            # Get earnings dates
            earnings_dates = self.earnings_collector.get_earnings_dates(ticker)
            last_result_date = earnings_dates.get("last_result_date")

            # Check if results are recent (within 45 days)
            if last_result_date:
                days_since = (datetime.now().date() - last_result_date).days
                if days_since > 45:
                    return self._create_result(
                        flag=0,
                        explanation=f"Last results were {days_since} days ago",
                        evidence=[],
                
                    )

            # Collect news about results
            news_items = self.news_collector.collect(ticker, company_name)

            # Filter for results-related news
            results_keywords = [
                "result", "quarterly", "earnings", "q1", "q2", "q3", "q4",
                "revenue", "profit", "loss", "beat", "miss", "estimate"
            ]

            results_news = [
                item for item in news_items
                if any(keyword in item.title.lower() or keyword in item.snippet.lower()
                       for keyword in results_keywords)
            ]

            if not results_news:
                return self._create_result(
                    flag=0,
                    explanation="No recent results news available",
                    evidence=[],
                
                )

            # Combine results news for analysis
            combined_text = "\n".join(
                [f"{item.title}: {item.snippet}" for item in results_news[:5]]
            )

            # Use LLM to analyze
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="Recent Results",
                context="Analyze quarterly results: revenue growth, profit growth, YoY/QoQ trends, analyst reactions",
            )

            # Create evidence
            evidence = [
                Evidence(
                    source_type="news",
                    source_id=item.url,
                    snippet=item.title,
                )
                for item in results_news[:3]
            ]

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing recent results for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

