"""Main orchestrator CLI for the satellite-analyser system."""

import asyncio
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import yaml
import typer
from loguru import logger

from core.types import Config, TickerReport, ParameterResult
from core.report_writer import write_csv_report, write_html_report, save_evidence
from parameters.base_parameter import BaseParameter
from parameters.sector_analyser import SectorAnalyser
from parameters.orderbook_analyser import OrderbookAnalyser
from parameters.recent_results_analyser import RecentResultsAnalyser
from parameters.upcoming_results_analyser import UpcomingResultsAnalyser
from parameters.telegram_sentiment_analyser import TelegramSentimentAnalyser
from parameters.technofunda_research_report_analyser import TechnofundaResearchReportAnalyser
from parameters.promoter_holding_analyser import PromoterHoldingAnalyser
from parameters.corporate_governance_analyser import CorporateGovernanceAnalyser
from parameters.geography_expansion_analyser import GeographyExpansionAnalyser
from parameters.product_launch_analyser import ProductLaunchAnalyser

app = typer.Typer()

# Configure logger
logger.remove()
logger.add(sys.stderr, level="INFO")
logger.add("logs/satellite-analyser_{time}.log", rotation="1 day", level="DEBUG")


def load_config(config_path: Path) -> Config:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to config file

    Returns:
        Config object
    """
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, "r") as f:
        config_dict = yaml.safe_load(f)

    return Config(**config_dict)


def load_parameter_analysers(config: Config) -> List[BaseParameter]:
    """
    Dynamically load all parameter analyser modules.

    Args:
        config: Application configuration

    Returns:
        List of parameter analyser instances
    """
    analysers = [
        SectorAnalyser(config),
        OrderbookAnalyser(config),
        RecentResultsAnalyser(config),
        UpcomingResultsAnalyser(config),
        TelegramSentimentAnalyser(config),
        TechnofundaResearchReportAnalyser(config),
        PromoterHoldingAnalyser(config),
        CorporateGovernanceAnalyser(config),
        GeographyExpansionAnalyser(config),
        ProductLaunchAnalyser(config),
    ]

    logger.info(f"Loaded {len(analysers)} parameter analysers")
    return analysers


async def analyze_ticker(
    ticker: str, analysers: List[BaseParameter], company_name: Optional[str] = None
) -> TickerReport:
    """
    Run all parameter analysers for a ticker.

    Args:
        ticker: Stock ticker symbol
        analysers: List of parameter analysers
        company_name: Optional company name

    Returns:
        TickerReport with all parameter results
    """
    logger.info(f"Analyzing ticker: {ticker}")
    results = {}

    for analyser in analysers:
        try:
            result = await analyser.analyse(ticker, company_name)
            results[analyser.parameter_name] = result
            logger.info(
                f"  {analyser.parameter_name}: flag={result.flag}, explanation={result.explanation[:50]}"
            )
        except Exception as e:
            logger.error(f"Error in {analyser.parameter_name}: {e}")
            # Create error result
            results[analyser.parameter_name] = ParameterResult(
                parameter_name=analyser.parameter_name,
                flag=0,
                explanation=f"Error: {str(e)[:100]}",
                evidence=[],
            )

    # Generate remarks
    remarks = generate_remarks(results)

    return TickerReport(
        ticker=ticker,
        company_name=company_name,
        date_scored=datetime.now(),
        parameters=results,
        remarks=remarks,
    )


def generate_remarks(results: dict[str, ParameterResult]) -> str:
    """
    Generate human-readable remarks from parameter results.

    Args:
        results: Dictionary of parameter results

    Returns:
        Combined remarks string
    """
    remarks = []
    for param_name, result in results.items():
        if result.flag != 0:
            evidence_str = "; ".join([e.source_id for e in result.evidence[:2]])
            if evidence_str:
                remarks.append(
                    f"- {param_name}: {result.flag:+d} ({result.explanation}; sources: {evidence_str})"
                )
            else:
                remarks.append(f"- {param_name}: {result.flag:+d} ({result.explanation})")

    if not remarks:
        return "No significant signals detected"

    return "\n".join(remarks)


def parse_ticker_list(tickers_input: str) -> List[tuple[str, Optional[str]]]:
    """
    Parse ticker list from command line or CSV file.

    Args:
        tickers_input: Comma-separated tickers or path to CSV

    Returns:
        List of (ticker, company_name) tuples
    """
    # Check if it's a file path
    if Path(tickers_input).exists():
        import pandas as pd

        df = pd.read_csv(tickers_input)
        if "ticker" not in df.columns:
            raise ValueError("CSV must have 'ticker' column")

        company_col = "company_name" if "company_name" in df.columns else None
        if company_col:
            return list(zip(df["ticker"], df[company_col]))
        else:
            return [(ticker, None) for ticker in df["ticker"]]
    else:
        # Parse as comma-separated list
        tickers = [t.strip() for t in tickers_input.split(",")]
        return [(ticker, None) for ticker in tickers]


@app.command()
def run(
    tickers: str = typer.Option(
        ..., "--tickers", help="Comma-separated ticker list or path to CSV"
    ),
    config_path: Path = typer.Option(
        Path("config.yaml"), "--config", help="Path to config file"
    ),
    output_dir: Optional[Path] = typer.Option(
        None, "--output", help="Output directory (overrides config)"
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run without saving reports"),
) -> None:
    """
    Run stock analysis pipeline for given tickers.

    Example:
        python -m core.runner --tickers "RELIANCE,TCS,INFY"
        python -m core.runner --tickers tickers.csv --config config.yaml
    """
    try:
        # Load configuration
        config = load_config(config_path)
        logger.info(f"Loaded config from {config_path}")

        # Override output directory if specified
        if output_dir:
            config.output["reports_folder"] = str(output_dir)
            config.output["evidence_folder"] = str(output_dir / "evidence")

        # Parse ticker list
        ticker_list = parse_ticker_list(tickers)
        logger.info(f"Processing {len(ticker_list)} tickers")

        # Load parameter analysers
        analysers = load_parameter_analysers(config)

        # Run analysis for each ticker
        reports = []
        for ticker, company_name in ticker_list:
            try:
                report = asyncio.run(analyze_ticker(ticker, analysers, company_name))
                reports.append(report)
            except Exception as e:
                logger.error(f"Failed to analyze {ticker}: {e}")
                continue

        if not reports:
            logger.error("No reports generated")
            raise typer.Exit(code=1)

        # Generate timestamp for report filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save reports
        if not dry_run:
            output_folder = Path(config.output["reports_folder"])
            output_folder.mkdir(parents=True, exist_ok=True)

            if config.output.get("generate_csv", True):
                csv_path = output_folder / f"report_{timestamp}.csv"
                write_csv_report(reports, csv_path)
                logger.info(f"CSV report saved to {csv_path}")

            if config.output.get("generate_html", True):
                html_path = output_folder / f"report_{timestamp}.html"
                write_html_report(reports, html_path)
                logger.info(f"HTML report saved to {html_path}")

            # Save evidence JSON files
            evidence_folder = Path(config.output["evidence_folder"])
            evidence_folder.mkdir(parents=True, exist_ok=True)
            for report in reports:
                evidence_path = evidence_folder / f"{report.ticker}_{timestamp}.json"
                save_evidence(report, evidence_path)

            logger.info("All reports generated successfully")
        else:
            logger.info("Dry run mode - reports not saved")
            # Print summary
            for report in reports:
                print(f"\n{report.ticker}:")
                for param_name, result in report.parameters.items():
                    if result.flag != 0:
                        print(f"  {param_name}: {result.flag:+d}")

    except Exception as e:
        logger.error(f"Error running analysis: {e}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()

