"""Upcoming results analyser - flags if results expected within 2 weeks."""

from typing import Optional
from datetime import datetime, date
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.earnings_collector import EarningsCollector


class UpcomingResultsAnalyser(BaseParameter):
    """
    Flag if results are expected within next 2 weeks.

    Flag Values:
    - +1: Results expected within 2 weeks
    - 0: No results expected within 2 weeks
    """

    def __init__(self, config: Config):
        """Initialize the upcoming results analyser."""
        super().__init__(config)
        self.earnings_collector = EarningsCollector(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "upcoming_results"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Check if results are expected within 2 weeks.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with upcoming results flag
        """
        logger.info(f"Checking upcoming results for {ticker}")

        try:
            # Get earnings dates
            earnings_dates = self.earnings_collector.get_earnings_dates(ticker)
            next_result_date = earnings_dates.get("next_result_date")

            if not next_result_date:
                return self._create_result(
                    flag=0,
                    explanation="No upcoming results date available",
                    evidence=[],
                
                )

            # Check if within 14 days
            days_until = (next_result_date - date.today()).days

            if 0 <= days_until <= 14:
                evidence = [
                    Evidence(
                        source_type="filing",
                        source_id="earnings_calendar",
                        snippet=f"Results scheduled for {next_result_date}",
                    )
                ]

                return self._create_result(
                    flag=1,
                    explanation=f"Results expected in {days_until} days ({next_result_date})",
                    evidence=evidence,
                    confidence=1.0,
                )
            else:
                return self._create_result(
                    flag=0,
                    explanation=f"Next results in {days_until} days",
                    evidence=[],
                
                )

        except Exception as e:
            logger.error(f"Error checking upcoming results for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

