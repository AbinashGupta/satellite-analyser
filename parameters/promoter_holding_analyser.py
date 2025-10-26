"""Promoter holding analyser - detects promoter shareholding changes."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.promoter_collector import PromoterCollector


class PromoterHoldingAnalyser(BaseParameter):
    """
    Detect promoter shareholding changes.

    Flag Values:
    - +1: Promoter holding increased
    - 0: No change or data not available
    - -1: Promoter holding decreased
    """

    def __init__(self, config: Config):
        """Initialize the promoter holding analyser."""
        super().__init__(config)
        self.promoter_collector = PromoterCollector(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "promoter_holding_change"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse promoter holding changes for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with promoter holding analysis
        """
        logger.info(f"Analysing promoter holding for {ticker}")

        try:
            # Get promoter holding data
            holding_data = self.promoter_collector.get_promoter_holding(ticker)

            current = holding_data.get("current_holding")
            previous = holding_data.get("previous_holding")
            change = holding_data.get("change")

            if change is None or current is None:
                return self._create_result(
                    flag=0,
                    explanation="Promoter holding data not available",
                    evidence=[],
                
                )

            # Determine flag based on change
            if change > 0:
                flag = 1
                explanation = f"Promoter holding increased from {previous:.2f}% to {current:.2f}%"
            elif change < 0:
                flag = -1
                explanation = f"Promoter holding decreased from {previous:.2f}% to {current:.2f}%"
            else:
                flag = 0
                explanation = f"Promoter holding unchanged at {current:.2f}%"

            # Create evidence
            evidence = [
                Evidence(
                    source_type="filing",
                    source_id="shareholding_pattern",
                    snippet=explanation,
                )
            ]

            return self._create_result(
                flag=flag,
                explanation=explanation,
                evidence=evidence,
                confidence=1.0,
                
            )

        except Exception as e:
            logger.error(f"Error analysing promoter holding for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

