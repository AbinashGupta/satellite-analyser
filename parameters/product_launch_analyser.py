"""Product launch analyser - detects new product launches."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.news_collector import NewsCollector
from nlp.llm_clients import OpenRouterClient


class ProductLaunchAnalyser(BaseParameter):
    """
    Detect new product launches.

    Flag Values:
    - +1: New product launch detected
    - 0: No product launch detected
    """

    def __init__(self, config: Config):
        """Initialize the product launch analyser."""
        super().__init__(config)
        self.news_collector = NewsCollector(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "product_launch"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse product launches for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with product launch analysis
        """
        logger.info(f"Analysing product launches for {ticker}")

        try:
            # Collect news
            news_items = self.news_collector.collect(ticker, company_name)

            if not news_items:
                return self._create_result(
                    flag=0,
                    explanation="No product launch news available",
                    evidence=[],
                
                )

            # Filter for launch-related news
            launch_keywords = [
                "launch", "introduces", "unveils", "new product", "release",
                "announces", "debut", "rollout", "offering"
            ]

            launch_news = [
                item for item in news_items
                if any(keyword in item.title.lower() or keyword in item.snippet.lower()
                       for keyword in launch_keywords)
            ]

            if not launch_news:
                return self._create_result(
                    flag=0,
                    explanation="No product launches detected",
                    evidence=[],
                
                )

            # Combine launch news for analysis
            combined_text = "\n".join(
                [f"{item.title}: {item.snippet}" for item in launch_news[:5]]
            )

            # Use LLM to analyze
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="Product Launch",
                context="Identify genuine product launches: new products, services, platforms, offerings",
            )

            # Force flag to be 0 or +1 (never negative for product launches)
            if result["flag"] < 0:
                result["flag"] = 0

            # Create evidence
            evidence = [
                Evidence(
                    source_type="news",
                    source_id=item.url,
                    snippet=item.title,
                )
                for item in launch_news[:3]
            ]

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing product launches for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

