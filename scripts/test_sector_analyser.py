#!/usr/bin/env python3
"""Test script for the enhanced sector analyser."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import yaml
from loguru import logger
from core.types import Config
from parameters.sector_analyser import SectorAnalyser


async def test_sector_analyser(ticker: str, company_name: str = None):
    """
    Test the sector analyser with a given ticker.

    Args:
        ticker: Stock ticker symbol
        company_name: Optional company name
    """
    logger.info(f"Testing sector analyser for {ticker}")

    # Load config
    config_path = Path(__file__).parent.parent / "config.yaml"
    with open(config_path) as f:
        config_dict = yaml.safe_load(f)
        config = Config(**config_dict)

    # Initialize analyser
    analyser = SectorAnalyser(config)

    # Run analysis
    logger.info("Starting analysis...")
    result = await analyser.analyse(ticker=ticker, company_name=company_name)

    # Print results
    print("\n" + "=" * 80)
    print(f"SECTOR ANALYSIS RESULTS FOR {ticker}")
    print("=" * 80)
    print(f"\nParameter: {result.parameter_name}")
    print(f"Flag: {result.flag}")
    print(f"Explanation: {result.explanation}")
    print(f"Confidence: {result.confidence}")
    print(f"\nEvidence ({len(result.evidence)} items):")
    for i, evidence in enumerate(result.evidence, 1):
        print(f"  {i}. [{evidence.source_type}] {evidence.snippet}")
        print(f"     URL: {evidence.source_id}")
    print("=" * 80 + "\n")

    return result


async def main():
    """Main test function."""
    # Test with a few example tickers
    test_cases = [
        ("AAPL", "Apple Inc."),
        ("TSLA", "Tesla Inc."),
        ("MSFT", "Microsoft Corporation"),
    ]

    print("\n🚀 Starting Sector Analyser Tests\n")

    for ticker, company_name in test_cases:
        try:
            await test_sector_analyser(ticker, company_name)
            await asyncio.sleep(2)  # Rate limiting between tests
        except Exception as e:
            logger.error(f"Test failed for {ticker}: {e}", exc_info=True)
            continue

    print("\n✅ All tests completed!\n")


if __name__ == "__main__":
    # Configure logger
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
        level="INFO",
    )

    # Run tests
    asyncio.run(main())


