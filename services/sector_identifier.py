"""Service to identify the sector for a given ticker."""

import os
import requests
from typing import Optional, Dict, Any
from loguru import logger
from functools import lru_cache


class SectorIdentifier:
    """Identifies the sector/industry for a given stock ticker."""

    def __init__(self):
        """Initialize the sector identifier."""
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        self.yahoo_finance_available = self._check_yfinance()

    def _check_yfinance(self) -> bool:
        """Check if yfinance is available."""
        try:
            import yfinance
            return True
        except ImportError:
            logger.warning("yfinance not installed - some sector identification methods unavailable")
            return False

    @lru_cache(maxsize=100)
    def identify_sector(self, ticker: str) -> Dict[str, Any]:
        """
        Identify the sector and industry for a given ticker.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dictionary with 'sector', 'industry', and 'source' keys
        """
        logger.info(f"Identifying sector for {ticker}")

        # Try yfinance first (most reliable and free)
        if self.yahoo_finance_available:
            result = self._identify_via_yfinance(ticker)
            if result:
                return result

        # Try Alpha Vantage as fallback
        if self.alpha_vantage_key:
            result = self._identify_via_alpha_vantage(ticker)
            if result:
                return result

        # Return unknown if all methods fail
        logger.warning(f"Could not identify sector for {ticker}")
        return {
            "sector": "Unknown",
            "industry": "Unknown",
            "source": "none",
        }

    def _identify_via_yfinance(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Identify sector using yfinance.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Sector information or None if failed
        """
        try:
            import yfinance as yf

            stock = yf.Ticker(ticker)
            info = stock.info

            sector = info.get("sector", "Unknown")
            industry = info.get("industry", "Unknown")

            if sector and sector != "Unknown":
                logger.info(f"Identified sector via yfinance: {sector} / {industry}")
                return {
                    "sector": sector,
                    "industry": industry,
                    "source": "yfinance",
                }
        except Exception as e:
            logger.debug(f"yfinance sector identification failed: {e}")

        return None

    def _identify_via_alpha_vantage(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Identify sector using Alpha Vantage API.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Sector information or None if failed
        """
        try:
            url = "https://www.alphavantage.co/query"
            params = {
                "function": "OVERVIEW",
                "symbol": ticker,
                "apikey": self.alpha_vantage_key,
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            sector = data.get("Sector", "Unknown")
            industry = data.get("Industry", "Unknown")

            if sector and sector != "Unknown":
                logger.info(f"Identified sector via Alpha Vantage: {sector} / {industry}")
                return {
                    "sector": sector,
                    "industry": industry,
                    "source": "alpha_vantage",
                }
        except Exception as e:
            logger.debug(f"Alpha Vantage sector identification failed: {e}")

        return None

    def get_sector_keywords(self, sector: str) -> list[str]:
        """
        Get relevant keywords for a sector to improve news search.

        Args:
            sector: Sector name

        Returns:
            List of keywords related to the sector
        """
        sector_keywords = {
            "Technology": ["tech", "software", "hardware", "AI", "cloud", "digital"],
            "Healthcare": ["pharma", "biotech", "medical", "drug", "clinical"],
            "Financial Services": ["banking", "fintech", "insurance", "lending"],
            "Energy": ["oil", "gas", "renewable", "solar", "wind", "power"],
            "Consumer Cyclical": ["retail", "e-commerce", "consumer", "shopping"],
            "Industrials": ["manufacturing", "industrial", "machinery", "aerospace"],
            "Real Estate": ["property", "REIT", "real estate", "housing"],
            "Basic Materials": ["mining", "metals", "chemicals", "commodities"],
            "Communication Services": ["telecom", "media", "entertainment", "5G"],
            "Consumer Defensive": ["food", "beverage", "household", "staples"],
            "Utilities": ["electric", "water", "utility", "infrastructure"],
        }

        return sector_keywords.get(sector, [])


