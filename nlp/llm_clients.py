"""LLM client for OpenRouter with keyword-based fallbacks."""

import os
import re
from typing import Dict, Any, Optional, List
import requests
from loguru import logger

from core.types import Config


class OpenRouterClient:
    """Client for OpenRouter API with keyword-based fallback."""

    def __init__(self, config: Config):
        """Initialize the OpenRouter client."""
        self.config = config
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = config.llm.get("default_model", "openai/gpt-4o")
        self.base_url = config.llm.get("api_base", "https://openrouter.ai/api/v1")
        self.fallback_enabled = config.llm.get("fallback_to_keywords", True)
        self.max_retries = config.llm.get("max_retries", 3)
        self.timeout = config.llm.get("timeout", 30)

        if not self.api_key:
            logger.warning("OPENROUTER_API_KEY not set - LLM calls will fail")

    def _call_llm(self, prompt: str, context: str, system_message: Optional[str] = None) -> str:
        """
        Make a call to the OpenRouter API.

        Args:
            prompt: Analysis instruction
            context: Text to analyze
            system_message: Optional system message

        Returns:
            LLM response text

        Raises:
            Exception if API call fails
        """
        if not self.api_key:
            raise Exception("OpenRouter API key not configured")

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": f"{prompt}\n\nContext:\n{context}"})

        payload = {
            "model": self.model,
            "messages": messages,
        }

        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    url, headers=headers, json=payload, timeout=self.timeout
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
            except Exception as e:
                logger.warning(f"LLM call attempt {attempt + 1} failed: {e}")
                if attempt == self.max_retries - 1:
                    raise

        raise Exception("All LLM call attempts failed")

    def analyze_sentiment(
        self, text: str, context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze sentiment of text with fallback to keyword-based analysis.

        Args:
            text: Text to analyze
            context: Optional context about what to look for

        Returns:
            Dictionary with 'sentiment' (positive/negative/neutral),
            'confidence', and 'reasoning'
        """
        try:
            prompt = f"Analyze the sentiment of the following text. Return only: positive, negative, or neutral."
            if context:
                prompt += f" Context: {context}"

            response = self._call_llm(prompt, text)
            sentiment = response.strip().lower()

            if sentiment not in ["positive", "negative", "neutral"]:
                # Try to extract from response
                if "positive" in sentiment:
                    sentiment = "positive"
                elif "negative" in sentiment:
                    sentiment = "negative"
                else:
                    sentiment = "neutral"

            return {
                "sentiment": sentiment,
                "confidence": 0.8,
                "reasoning": response,
            }
        except Exception as e:
            logger.warning(f"LLM sentiment analysis failed: {e}")
            if self.fallback_enabled:
                logger.info("Falling back to keyword-based sentiment")
                return self._keyword_sentiment(text)
            raise

    def _keyword_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Keyword-based sentiment analysis fallback.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with sentiment analysis
        """
        text_lower = text.lower()

        positive_keywords = [
            "growth", "increase", "positive", "strong", "buy", "bullish", "gain",
            "profit", "revenue", "expansion", "success", "win", "award", "best",
            "outperform", "upgrade", "surge", "rally", "boom", "opportunity"
        ]

        negative_keywords = [
            "decline", "loss", "negative", "weak", "sell", "bearish", "fall",
            "decrease", "drop", "concern", "risk", "fraud", "investigation",
            "penalty", "downgrade", "miss", "disappoint", "crisis", "problem"
        ]

        positive_count = sum(1 for kw in positive_keywords if kw in text_lower)
        negative_count = sum(1 for kw in negative_keywords if kw in text_lower)

        if positive_count > negative_count:
            sentiment = "positive"
            confidence = min(0.9, 0.5 + (positive_count - negative_count) * 0.1)
        elif negative_count > positive_count:
            sentiment = "negative"
            confidence = min(0.9, 0.5 + (negative_count - positive_count) * 0.1)
        else:
            sentiment = "neutral"
            confidence = 0.5

        return {
            "sentiment": sentiment,
            "confidence": confidence,
            "reasoning": f"Keyword-based: {positive_count} positive, {negative_count} negative keywords",
        }

    def extract_flag_with_reasoning(
        self, text: str, parameter_name: str, context: Optional[str] = None, detailed: bool = False
    ) -> Dict[str, Any]:
        """
        Extract a flag (-1, 0, +1) with reasoning from text.

        Args:
            text: Text to analyze
            parameter_name: Name of the parameter being analyzed
            context: Optional context about what to look for
            detailed: If True, generate detailed explanation (for single stock analysis)

        Returns:
            Dictionary with 'flag', 'explanation', and 'confidence'
        """
        try:
            if detailed:
                system_message = (
                    "You are an expert stock market analyst. Analyze the provided information "
                    "and return a flag: +1 (positive signal), 0 (neutral/no signal), "
                    "or -1 (negative signal). Provide a comprehensive, detailed explanation "
                    "of at least 100 words with specific evidence, trends, implications, and reasoning. "
                    "Write complete sentences and ensure your explanation is thorough and well-structured."
                )
                explanation_instruction = "comprehensive explanation of at least 100 words with specific evidence, trends, and implications. Use complete sentences."
                max_length = 2000  # Allow longer response, will be truncated smartly
            else:
                system_message = (
                    "You are a stock market analyst. Analyze the provided information "
                    "and return a flag: +1 (positive signal), 0 (neutral/no signal), "
                    "or -1 (negative signal). Also provide a brief explanation (1-2 sentences)."
                )
                explanation_instruction = "brief explanation (1-2 sentences)"
                max_length = 250

            prompt = f"Parameter: {parameter_name}\n"
            if context:
                prompt += f"Context: {context}\n"
            prompt += (
                "Analyze and respond in this exact format:\n"
                f"Flag: [+1, 0, or -1]\n"
                f"Explanation: [{explanation_instruction}]"
            )

            response = self._call_llm(prompt, text, system_message)

            # Parse response
            flag_match = re.search(r"Flag:\s*([+-]?[01])", response)
            explanation_match = re.search(r"Explanation:\s*(.+)", response, re.DOTALL)

            if flag_match:
                flag = int(flag_match.group(1))
            else:
                # Fallback to sentiment-based flag
                sentiment = self.analyze_sentiment(text, context)
                if sentiment["sentiment"] == "positive":
                    flag = 1
                elif sentiment["sentiment"] == "negative":
                    flag = -1
                else:
                    flag = 0

            # Extract explanation without hard truncation - let the base parameter handle smart truncation
            if explanation_match:
                explanation = explanation_match.group(1).strip()
                # Only enforce max_length as a hard limit to prevent extremely long responses
                if len(explanation) > max_length:
                    explanation = explanation[:max_length]
            else:
                explanation = response[:max_length]

            return {
                "flag": flag,
                "explanation": explanation,
                "confidence": 0.8,
            }
        except Exception as e:
            logger.warning(f"LLM flag extraction failed: {e}")
            if self.fallback_enabled:
                logger.info("Falling back to keyword-based flag extraction")
                return self._keyword_flag_extraction(text, parameter_name, detailed=detailed)
            raise

    def _keyword_flag_extraction(
        self, text: str, parameter_name: str, detailed: bool = False
    ) -> Dict[str, Any]:
        """
        Keyword-based flag extraction fallback.

        Args:
            text: Text to analyze
            parameter_name: Name of the parameter
            detailed: If True, include more context in explanation

        Returns:
            Dictionary with flag and explanation
        """
        sentiment = self._keyword_sentiment(text)
        max_length = 800 if detailed else 200

        if sentiment["sentiment"] == "positive":
            flag = 1
            base_explanation = f"{parameter_name}: Positive signals detected"
            if detailed:
                explanation = f"{base_explanation}. Analysis based on keyword patterns shows favorable indicators. " \
                             f"However, detailed LLM analysis was unavailable (keyword-based fallback)."
            else:
                explanation = f"{base_explanation} (keyword-based)"
        elif sentiment["sentiment"] == "negative":
            flag = -1
            base_explanation = f"{parameter_name}: Negative signals detected"
            if detailed:
                explanation = f"{base_explanation}. Analysis based on keyword patterns shows unfavorable indicators. " \
                             f"However, detailed LLM analysis was unavailable (keyword-based fallback)."
            else:
                explanation = f"{base_explanation} (keyword-based)"
        else:
            flag = 0
            base_explanation = f"{parameter_name}: No clear signals"
            if detailed:
                explanation = f"{base_explanation}. Analysis based on keyword patterns shows neutral or mixed indicators. " \
                             f"However, detailed LLM analysis was unavailable (keyword-based fallback)."
            else:
                explanation = f"{base_explanation} (keyword-based)"

        return {
            "flag": flag,
            "explanation": explanation[:max_length],
            "confidence": sentiment["confidence"],
        }

    def summarize_text(self, text: str, max_length: int = 200) -> str:
        """
        Summarize text to a maximum length (in words).

        Args:
            text: Text to summarize
            max_length: Maximum length of summary in words

        Returns:
            Summarized text
        """
        try:
            system_message = (
                "You are a financial news summarizer. Extract key information relevant to stock market and sector analysis. "
                "Focus on: sector trends, regulatory changes, market sentiment, government policies, demand patterns, and industry outlook."
            )
            
            prompt = (
                f"Summarize the following news article in approximately {max_length} words. "
                f"Focus on information relevant to sector trends, market analysis, and financial implications. "
                f"Be concise but comprehensive:\n\n{text}"
            )
            
            response = self._call_llm(prompt, text, system_message)
            
            # Ensure response doesn't exceed max_length words
            words = response.split()
            if len(words) > max_length:
                response = " ".join(words[:max_length]) + "..."
            
            return response
        except Exception as e:
            logger.warning(f"LLM summarization failed: {e}")
            # Simple truncation fallback (by words)
            words = text.split()
            if len(words) > max_length:
                return " ".join(words[:max_length]) + "..."
            return text

