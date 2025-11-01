"""Abstract base class for all parameter analysers."""

from abc import ABC, abstractmethod
from typing import List, Optional
from core.types import ParameterResult, Config, Evidence


class BaseParameter(ABC):
    """Abstract base class for all parameter analysers."""

    def __init__(self, config: Config):
        """
        Initialize the parameter analyser.

        Args:
            config: Application configuration
        """
        self.config = config

    @property
    @abstractmethod
    def parameter_name(self) -> str:
        """Return the parameter name."""
        pass

    @abstractmethod
    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse the parameter for a given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name for better search
            detailed: If True, provide detailed explanation (for single stock view)

        Returns:
            ParameterResult with flag, explanation, and evidence
        """
        pass

    def _create_result(
        self, flag: int, explanation: str, evidence: List[Evidence], confidence: Optional[float] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Helper to create a ParameterResult.

        Args:
            flag: -1, 0, or +1
            explanation: Explanation text (will be truncated smartly if needed)
            evidence: List of Evidence objects
            confidence: Optional confidence score
            detailed: If True, allow longer explanations

        Returns:
            ParameterResult object
        """
        # Smart truncation: complete the sentence after minimum length
        if detailed:
            # For detailed mode: at least 100 words, allow up to 5000 chars for full LLM response
            truncated_explanation = self._smart_truncate(explanation, min_words=100, max_chars=5000)
        else:
            # For brief mode: keep it short
            truncated_explanation = explanation[:240]
        
        return ParameterResult(
            parameter_name=self.parameter_name,
            flag=flag,
            explanation=truncated_explanation,
            evidence=evidence,
            confidence=confidence,
        )
    
    def _smart_truncate(self, text: str, min_words: int = 100, max_chars: int = 1200) -> str:
        """
        Truncate text to at least min_words, completing the sentence.
        
        Args:
            text: Text to truncate
            min_words: Minimum number of words to include
            max_chars: Maximum characters (hard limit)
        
        Returns:
            Truncated text with completed sentence
        """
        if not text:
            return text
        
        # If text is already short enough, return as is
        if len(text) <= max_chars:
            words = text.split()
            if len(words) <= min_words:
                return text
        
        # Get at least min_words
        words = text.split()
        if len(words) <= min_words:
            # Less than minimum, return all
            return text
        
        # Build text with at least min_words
        result_words = words[:min_words]
        result_text = ' '.join(result_words)
        
        # Find the next sentence-ending punctuation
        remaining_text = ' '.join(words[min_words:])
        
        # Look for sentence endings: . ! ? followed by space or end of string
        import re
        sentence_end = re.search(r'[.!?](?:\s|$)', remaining_text)
        
        if sentence_end:
            # Include text up to and including the punctuation
            additional_text = remaining_text[:sentence_end.end()].strip()
            result_text = result_text + ' ' + additional_text
        else:
            # No sentence ending found, just add a few more words if available
            extra_words = words[min_words:min(min_words + 10, len(words))]
            if extra_words:
                result_text = result_text + ' ' + ' '.join(extra_words)
            # Add ellipsis if we cut it off
            if len(words) > min_words + 10:
                result_text = result_text + '...'
        
        # Enforce hard character limit
        if len(result_text) > max_chars:
            result_text = result_text[:max_chars].rsplit(' ', 1)[0] + '...'
        
        return result_text.strip()

