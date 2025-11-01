"""Analysis service integrating with existing core."""

import sys
import os
from pathlib import Path
from typing import List, Dict, Optional
from fastapi import WebSocket
from loguru import logger

# Add parent directory to path to import core modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.types import Config, ParameterResult, TickerReport
from core.runner import load_config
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

from backend.services.job_manager import job_manager

# Parameter ID to class mapping
PARAMETER_MAP = {
    "sector_analysis": SectorAnalyser,
    "orderbook_changes": OrderbookAnalyser,
    "recent_results": RecentResultsAnalyser,
    "upcoming_results": UpcomingResultsAnalyser,
    "telegram_sentiment": TelegramSentimentAnalyser,
    "technofunda_report": TechnofundaResearchReportAnalyser,
    "promoter_holding_change": PromoterHoldingAnalyser,
    "corporate_governance": CorporateGovernanceAnalyser,
    "geography_expansion": GeographyExpansionAnalyser,
    "product_launch": ProductLaunchAnalyser,
}


def load_selected_analysers(config: Config, selected_parameters: List[str]) -> List[BaseParameter]:
    """Load only selected parameter analysers."""
    analysers = []
    for param_id in selected_parameters:
        if param_id in PARAMETER_MAP:
            analyser_class = PARAMETER_MAP[param_id]
            analysers.append(analyser_class(config))
        else:
            logger.warning(f"Unknown parameter: {param_id}")
    return analysers


async def run_single_ticker_analysis(
    ticker: str,
    selected_parameters: List[str],
    websocket: WebSocket,
):
    """Run analysis for single ticker with WebSocket updates."""
    try:
        # Load config
        config = load_config(Path("config.yaml"))
        analysers = load_selected_analysers(config, selected_parameters)

        if not analysers:
            await websocket.send_json({
                "type": "error",
                "data": {"message": "No valid parameters selected"}
            })
            return

        # Send start message
        await websocket.send_json({
            "type": "started",
            "ticker": ticker,
            "total_parameters": len(analysers)
        })

        results = {}
        for i, analyser in enumerate(analysers):
            # Send progress message
            await websocket.send_json({
                "type": "parameter_progress",
                "data": {
                    "parameter": analyser.parameter_name,
                    "progress": int((i / len(analysers)) * 100)
                }
            })

            try:
                # Run analysis with detailed=True for single ticker view
                result = await analyser.analyse(ticker, detailed=True)
                results[analyser.parameter_name] = result

                # Send completion message for this parameter
                await websocket.send_json({
                    "type": "parameter_complete",
                    "data": {
                        "parameter": analyser.parameter_name,
                        "result": {
                            "parameter_name": result.parameter_name,
                            "flag": result.flag,
                            "explanation": result.explanation,
                            "evidence": [
                                {
                                    "source_type": e.source_type,
                                    "source_id": e.source_id,
                                    "snippet": e.snippet,
                                    "relevance_score": e.relevance_score,
                                }
                                for e in result.evidence
                            ],
                            "confidence": result.confidence,
                        }
                    }
                })
            except Exception as e:
                logger.error(f"Error analyzing {analyser.parameter_name}: {e}")
                # Send error for this parameter but continue
                await websocket.send_json({
                    "type": "parameter_complete",
                    "data": {
                        "parameter": analyser.parameter_name,
                        "result": {
                            "parameter_name": analyser.parameter_name,
                            "flag": 0,
                            "explanation": f"Error: {str(e)[:100]}",
                            "evidence": [],
                            "confidence": None,
                        }
                    }
                })

        # Generate remarks
        remarks_list = []
        for param_name, result in results.items():
            if result.flag != 0:
                evidence_str = "; ".join([e.source_id for e in result.evidence[:2]])
                if evidence_str:
                    remarks_list.append(
                        f"- {param_name}: {result.flag:+d} ({result.explanation}; sources: {evidence_str})"
                    )
                else:
                    remarks_list.append(f"- {param_name}: {result.flag:+d} ({result.explanation})")

        remarks = "\n".join(remarks_list) if remarks_list else "No significant signals detected"

        # Send final completion
        await websocket.send_json({
            "type": "completed",
            "data": {
                "ticker": ticker,
                "remarks": remarks,
                "results": {
                    k: {
                        "parameter_name": v.parameter_name,
                        "flag": v.flag,
                        "explanation": v.explanation,
                        "evidence": [
                            {
                                "source_type": e.source_type,
                                "source_id": e.source_id,
                                "snippet": e.snippet,
                                "relevance_score": e.relevance_score,
                            }
                            for e in v.evidence
                        ],
                        "confidence": v.confidence,
                    }
                    for k, v in results.items()
                }
            }
        })

    except Exception as e:
        logger.error(f"Error in single ticker analysis: {e}")
        await websocket.send_json({
            "type": "error",
            "data": {"message": str(e)}
        })


async def run_bulk_analysis(
    tickers: List[str],
    selected_parameters: List[str],
    job_id: str,
):
    """Run analysis for multiple tickers with job status updates."""
    try:
        # Update job to running
        job_manager.update_status(job_id, status="running")

        # Load config
        config = load_config(Path("config.yaml"))
        analysers = load_selected_analysers(config, selected_parameters)

        if not analysers:
            job_manager.update_status(job_id, status="failed", error="No valid parameters selected")
            return

        # Process each ticker
        for i, ticker in enumerate(tickers):
            job_manager.update_status(
                job_id,
                current_ticker=ticker,
                completed_tickers=i
            )

            try:
                results = {}
                for analyser in analysers:
                    result = await analyser.analyse(ticker)
                    results[analyser.parameter_name] = result

                # Generate remarks
                remarks_list = []
                for param_name, result in results.items():
                    if result.flag != 0:
                        evidence_str = "; ".join([e.source_id for e in result.evidence[:2]])
                        if evidence_str:
                            remarks_list.append(
                                f"- {param_name}: {result.flag:+d} ({result.explanation}; sources: {evidence_str})"
                            )
                        else:
                            remarks_list.append(f"- {param_name}: {result.flag:+d} ({result.explanation})")

                remarks = "\n".join(remarks_list) if remarks_list else "No significant signals detected"

                # Add result
                job_manager.add_result(job_id, {
                    "ticker": ticker,
                    "company_name": None,
                    "parameters": {
                        k: {
                            "parameter_name": v.parameter_name,
                            "flag": v.flag,
                            "explanation": v.explanation,
                            "evidence": [
                                {
                                    "source_type": e.source_type,
                                    "source_id": e.source_id,
                                    "snippet": e.snippet,
                                    "relevance_score": e.relevance_score,
                                }
                                for e in v.evidence
                            ],
                            "confidence": v.confidence,
                        }
                        for k, v in results.items()
                    },
                    "remarks": remarks,
                    "date_scored": str(TickerReport(
                        ticker=ticker,
                        parameters=results,
                        remarks=remarks
                    ).date_scored)
                })

            except Exception as e:
                logger.error(f"Error analyzing {ticker}: {e}")
                # Continue with other tickers

        # Mark as completed
        job_manager.update_status(
            job_id,
            status="completed",
            completed_tickers=len(tickers)
        )

    except Exception as e:
        logger.error(f"Error in bulk analysis: {e}")
        job_manager.update_status(job_id, status="failed", error=str(e))

