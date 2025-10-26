"""Telegram sentiment analyser - gauges sentiment from Telegram discussions."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.telegram_collector import TelegramCollector
from nlp.llm_clients import OpenRouterClient


class TelegramSentimentAnalyser(BaseParameter):
    """
    Gauge sentiment from Telegram channel discussions.

    Flag Values:
    - +1: Positive chatter, high engagement, bullish sentiment
    - 0: No mentions or neutral sentiment
    - -1: Negative chatter, bearish sentiment
    """

    def __init__(self, config: Config):
        """Initialize the Telegram sentiment analyser."""
        super().__init__(config)
        self.telegram_collector = TelegramCollector(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "telegram_sentiment"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse Telegram sentiment for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with Telegram sentiment analysis
        """
        logger.info(f"Analysing Telegram sentiment for {ticker}")

        try:
            # Collect Telegram messages
            messages = await self.telegram_collector.collect(ticker, company_name)

            if not messages:
                return self._create_result(
                    flag=0,
                    explanation="No Telegram mentions found",
                    evidence=[],
                
                )

            # Combine messages for analysis
            combined_text = "\n".join([msg.text for msg in messages[:10]])

            # Use LLM to analyze sentiment
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="Telegram Sentiment",
                context=f"Analyze sentiment from {len(messages)} Telegram messages. Consider bullish/bearish tone and engagement level.",
            )

            # Create evidence
            evidence = [
                Evidence(
                    source_type="telegram",
                    source_id=msg.permalink,
                    snippet=msg.text[:100],
                )
                for msg in messages[:3]
            ]

            explanation = result["explanation"]
            if len(messages) > 0:
                explanation = f"{len(messages)} mentions. {explanation}"

            return self._create_result(
                flag=result["flag"],
                explanation=explanation,
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing Telegram for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

