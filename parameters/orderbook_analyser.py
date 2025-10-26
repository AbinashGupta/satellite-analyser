"""Orderbook analyser - detects new orders or orderbook changes."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.news_collector import NewsCollector
from nlp.llm_clients import OpenRouterClient


class OrderbookAnalyser(BaseParameter):
    """
    Analyse orderbook changes and new orders.

    Flag Values:
    - +1: New large order(s) or positive orderbook news
    - 0: No significant orderbook news
    - -1: Order cancellations or negative orderbook news
    """

    def __init__(self, config: Config):
        """Initialize the orderbook analyser."""
        super().__init__(config)
        self.news_collector = NewsCollector(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "orderbook_changes"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse orderbook changes for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with orderbook analysis
        """
        logger.info(f"Analysing orderbook for {ticker}")

        try:
            # Collect news
            news_items = self.news_collector.collect(ticker, company_name)

            if not news_items:
                return self._create_result(
                    flag=0,
                    explanation="No orderbook news available",
                    evidence=[],
                
                )

            # Filter for order-related news
            order_keywords = [
                "order", "contract", "wins", "awarded", "bags", "secures",
                "cancellation", "lost", "tender"
            ]

            order_news = [
                item for item in news_items
                if any(keyword in item.title.lower() or keyword in item.snippet.lower()
                       for keyword in order_keywords)
            ]

            if not order_news:
                return self._create_result(
                    flag=0,
                    explanation="No order-related news found",
                    evidence=[],
                
                )

            # Combine order news for analysis
            combined_text = "\n".join(
                [f"{item.title}: {item.snippet}" for item in order_news[:5]]
            )

            # Use LLM to analyze
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="Orderbook Changes",
                context="Analyze new orders, contract wins, order cancellations, and orderbook strength",
            )

            # Create evidence
            evidence = [
                Evidence(
                    source_type="news",
                    source_id=item.url,
                    snippet=item.title,
                )
                for item in order_news[:3]
            ]

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing orderbook for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

