"""Local LLM client for Ollama and LM Studio."""

import os
import requests
from typing import Optional, Dict, Any
from loguru import logger


class LocalLLMClient:
    """Client for local LLM services (Ollama, LM Studio)."""

    def __init__(self, provider: str = "ollama", base_url: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize the local LLM client.

        Args:
            provider: 'ollama' or 'lmstudio'
            base_url: Base URL for the LLM service
            model: Model name to use
        """
        self.provider = provider.lower()

        # Set default URLs and models based on provider
        if self.provider == "ollama":
            self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            self.model = model or os.getenv("OLLAMA_MODEL", "llama3.2")
            self.api_endpoint = f"{self.base_url}/api/generate"
        elif self.provider == "lmstudio":
            self.base_url = base_url or os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234")
            self.model = model or os.getenv("LMSTUDIO_MODEL", "local-model")
            self.api_endpoint = f"{self.base_url}/v1/chat/completions"
        else:
            raise ValueError(f"Unsupported provider: {provider}. Use 'ollama' or 'lmstudio'")

        self.timeout = 120  # Local models can be slower
        logger.info(f"Initialized {self.provider} client at {self.base_url} with model {self.model}")

    def is_available(self) -> bool:
        """
        Check if the local LLM service is available.

        Returns:
            True if service is reachable, False otherwise
        """
        try:
            if self.provider == "ollama":
                response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            else:  # lmstudio
                response = requests.get(f"{self.base_url}/v1/models", timeout=5)

            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Local LLM service not available: {e}")
            return False

    def generate(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> Optional[str]:
        """
        Generate text using the local LLM.

        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text or None if failed
        """
        try:
            if self.provider == "ollama":
                return self._generate_ollama(prompt, system_prompt, max_tokens)
            else:  # lmstudio
                return self._generate_lmstudio(prompt, system_prompt, max_tokens)
        except Exception as e:
            logger.error(f"Local LLM generation failed: {e}")
            return None

    def _generate_ollama(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> Optional[str]:
        """
        Generate text using Ollama API.

        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text or None
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
            }
        }

        if system_prompt:
            payload["system"] = system_prompt

        response = requests.post(
            self.api_endpoint,
            json=payload,
            timeout=self.timeout
        )
        response.raise_for_status()

        result = response.json()
        return result.get("response", "").strip()

    def _generate_lmstudio(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> Optional[str]:
        """
        Generate text using LM Studio API (OpenAI-compatible).

        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text or None
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0.7,
        }

        response = requests.post(
            self.api_endpoint,
            json=payload,
            timeout=self.timeout
        )
        response.raise_for_status()

        result = response.json()
        return result["choices"][0]["message"]["content"].strip()

    def summarize_text(self, text: str, max_length: int = 500) -> Optional[str]:
        """
        Summarize text using the local LLM.

        Args:
            text: Text to summarize
            max_length: Maximum length of summary in words

        Returns:
            Summarized text or None
        """
        system_prompt = (
            "You are a financial news summarizer. Extract key information relevant to stock market and sector analysis. "
            "Focus on: sector trends, regulatory changes, market sentiment, government policies, demand patterns, and industry outlook."
        )

        prompt = (
            f"Summarize the following news article in approximately {max_length} words. "
            f"Focus on information relevant to sector trends, market analysis, and financial implications. "
            f"Be concise but comprehensive:\n\n{text[:8000]}"
        )

        response = self.generate(prompt, system_prompt, max_tokens=max_length * 2)
        
        # Ensure response doesn't exceed max_length words
        if response:
            words = response.split()
            if len(words) > max_length:
                response = " ".join(words[:max_length]) + "..."
        
        return response

    def summarize_multiple_articles(self, articles: Dict[str, str], max_summary_length: int = 300) -> str:
        """
        Summarize multiple articles into a single comprehensive summary.

        Args:
            articles: Dictionary mapping article URLs to their content
            max_summary_length: Maximum length of each article summary

        Returns:
            Combined summary of all articles
        """
        if not articles:
            return ""

        summaries = []
        for url, content in articles.items():
            summary = self.summarize_text(content, max_length=max_summary_length)
            if summary:
                summaries.append(summary)

        if not summaries:
            return ""

        # Combine all summaries
        combined = "\n\n".join(summaries)

        # If combined summary is too long, summarize again
        if len(combined.split()) > 1500:
            system_prompt = (
                "You are a financial analyst. Synthesize multiple news summaries into a cohesive sector analysis. "
                "Identify common themes, trends, and overall sentiment."
            )
            prompt = f"Synthesize these news summaries into a comprehensive sector analysis (max 500 words):\n\n{combined}"
            final_summary = self.generate(prompt, system_prompt, max_tokens=1000)
            return final_summary or combined

        return combined

    def extract_sector_insights(self, text: str) -> Dict[str, Any]:
        """
        Extract structured sector insights from text.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with sector insights
        """
        system_prompt = (
            "You are a financial analyst. Extract key sector insights from the provided text. "
            "Identify: 1) Key trends, 2) Regulatory changes, 3) Market sentiment, 4) Growth drivers, 5) Risks."
        )

        prompt = (
            f"Analyze the following text and extract key sector insights. "
            f"Format your response as:\n"
            f"TRENDS: [key trends]\n"
            f"REGULATORY: [regulatory changes]\n"
            f"SENTIMENT: [market sentiment]\n"
            f"DRIVERS: [growth drivers]\n"
            f"RISKS: [key risks]\n\n"
            f"Text:\n{text[:6000]}"
        )

        response = self.generate(prompt, system_prompt, max_tokens=800)

        if not response:
            return {}

        # Parse the structured response
        insights = {}
        for line in response.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip().lower()
                insights[key] = value.strip()

        return insights


