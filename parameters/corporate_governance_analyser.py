"""Corporate governance analyser - detects governance issues."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.news_collector import NewsCollector
from nlp.llm_clients import OpenRouterClient


class CorporateGovernanceAnalyser(BaseParameter):
    """
    Detect corporate governance issues.

    Flag Values:
    - 0: No governance issues detected
    - -1: Governance issues found
    """

    def __init__(self, config: Config):
        """Initialize the corporate governance analyser."""
        super().__init__(config)
        self.news_collector = NewsCollector(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "corporate_governance"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse corporate governance issues for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with governance analysis
        """
        logger.info(f"Analysing corporate governance for {ticker}")

        try:
            # Collect news
            news_items = self.news_collector.collect(ticker, company_name)

            if not news_items:
                return self._create_result(
                    flag=0,
                    explanation="No governance news available",
                    evidence=[],
                
                )

            # Filter for governance-related news
            governance_keywords = [
                "investigation", "fraud", "audit", "penalty", "sebi", "suspension",
                "probe", "irregularities", "compliance", "violation", "misconduct",
                "regulator", "fine", "ban"
            ]

            governance_news = [
                item for item in news_items
                if any(keyword in item.title.lower() or keyword in item.snippet.lower()
                       for keyword in governance_keywords)
            ]

            if not governance_news:
                return self._create_result(
                    flag=0,
                    explanation="No governance issues detected",
                    evidence=[],
                
                )

            # Combine governance news for analysis
            combined_text = "\n".join(
                [f"{item.title}: {item.snippet}" for item in governance_news[:5]]
            )

            # Use LLM to analyze
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="Corporate Governance",
                context="Identify genuine corporate governance issues: fraud, investigations, penalties, violations",
            )

            # Force flag to be 0 or -1 (never positive for governance issues)
            if result["flag"] > 0:
                result["flag"] = 0

            # Create evidence
            evidence = [
                Evidence(
                    source_type="news",
                    source_id=item.url,
                    snippet=item.title,
                )
                for item in governance_news[:3]
            ]

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing governance for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

