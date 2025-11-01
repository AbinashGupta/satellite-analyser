"""Analysis service integrating with existing core."""

import sys
import os
from pathlib import Path
from typing import List, Dict, Optional
from fastapi import WebSocket
from loguru import logger
from datetime import datetime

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
from backend.services.ai_analysis_service import AIAnalysisService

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


def should_use_ai_one_shot(config: Config) -> bool:
    """Check if AI one-shot analysis should be used based on config."""
    return config.analysis.get('use_ai_one_shot', True)  # Default: True


def get_ai_service(config: Config) -> Optional[AIAnalysisService]:
    """Get AI analysis service instance from config."""
    try:
        # Use OpenRouter config from llm section
        llm_config = config.llm
        openai_config = config.openai if hasattr(config, 'openai') else {}
        analysis_config = config.analysis
        
        # Prefer OpenRouter model format, fallback to openai config
        model = llm_config.get('default_model', openai_config.get('model', 'openai/gpt-4o'))
        api_base = llm_config.get('api_base', 'https://openrouter.ai/api/v1')
        timeout = analysis_config.get('openai_timeout', openai_config.get('timeout', llm_config.get('timeout', 120)))
        
        # Get API key from environment (OPENROUTER_API_KEY)
        api_key = os.getenv("OPENROUTER_API_KEY")
        
        return AIAnalysisService(model=model, timeout=timeout, api_base=api_base, api_key=api_key)
    except Exception as e:
        logger.error(f"Failed to initialize AI service: {e}")
        return None


async def run_single_ticker_analysis(
    ticker: str,
    selected_parameters: List[str],
    websocket: WebSocket,
):
    """Run analysis for single ticker with WebSocket updates."""
    try:
        # Load config
        config = load_config(Path("config.yaml"))
        
        # Check if we should use AI one-shot analysis
        use_ai = should_use_ai_one_shot(config)
        
        if not selected_parameters:
            await websocket.send_json({
                "type": "error",
                "data": {"message": "No valid parameters selected"}
            })
            return

        # Send start message
        await websocket.send_json({
            "type": "started",
            "ticker": ticker,
            "total_parameters": len(selected_parameters)
        })

        if use_ai:
            # Use AI one-shot analysis
            await _run_single_ticker_ai_analysis(ticker, selected_parameters, websocket, config)
        else:
            # Use legacy individual analyser approach
            await _run_single_ticker_legacy_analysis(ticker, selected_parameters, websocket, config)

    except Exception as e:
        logger.error(f"Error in single ticker analysis: {e}")
        await websocket.send_json({
            "type": "error",
            "data": {"message": str(e)}
        })


async def _run_single_ticker_ai_analysis(
    ticker: str,
    selected_parameters: List[str],
    websocket: WebSocket,
    config: Config,
):
    """Run single ticker analysis using AI service."""
    ai_service = get_ai_service(config)
    
    if not ai_service:
        # Fallback to legacy if AI service unavailable
        logger.warning("AI service unavailable, falling back to legacy analysis")
        await _run_single_ticker_legacy_analysis(ticker, selected_parameters, websocket, config)
        return
    
    try:
        # Send progress update
        await websocket.send_json({
            "type": "parameter_progress",
            "data": {
                "message": "analyzing...",
                "progress": 20
            }
        })
        
        # Send progress update
        await websocket.send_json({
            "type": "parameter_progress",
            "data": {
                "message": "searching web...",
                "progress": 40
            }
        })
        
        # Run AI analysis
        parameter_results, overall_summary, full_ai_response, ai_error = await ai_service.analyze_ticker(
            ticker, selected_parameters
        )
        
        # LOG OUTPUT BEFORE PROCESSING
        logger.info(f"=== AI Analysis Results for {ticker} ===")
        logger.info(f"Parameter results count: {len(parameter_results)}")
        logger.info(f"Overall summary: {overall_summary[:200] if overall_summary else 'None'}...")
        logger.info(f"AI error flag: {ai_error}")
        logger.info(f"Full AI response type: {type(full_ai_response)}")
        logger.info(f"Full AI response keys: {list(full_ai_response.keys()) if isinstance(full_ai_response, dict) else 'Not a dict'}")
        
        for param_name, param_result in parameter_results.items():
            logger.info(f"  Parameter: {param_name}")
            logger.info(f"    Flag: {param_result.flag} (type: {type(param_result.flag)})")
            logger.info(f"    Explanation length: {len(param_result.explanation) if param_result.explanation else 0}")
            logger.info(f"    Explanation preview: {param_result.explanation[:100] if param_result.explanation else 'None'}...")
            logger.info(f"    Evidence count: {len(param_result.evidence)}")
        
        # Send progress update
        await websocket.send_json({
            "type": "parameter_progress",
            "data": {
                "message": "synthesizing results...",
                "progress": 80
            }
        })
        
        # Convert ParameterResult objects to dict format
        results_dict = {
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
            for k, v in parameter_results.items()
        }
        
        # Generate remarks from overall summary or parameter results
        remarks = overall_summary if overall_summary else "Analysis completed"
        
        # LOG OUTPUT BEFORE SENDING TO UI
        logger.info(f"=== Preparing to send to UI ===")
        logger.info(f"Results dict count: {len(results_dict)}")
        logger.info(f"Results dict keys: {list(results_dict.keys())}")
        logger.info(f"Remarks: {remarks[:200] if remarks else 'None'}...")
        logger.info(f"Full AI response (first 500 chars): {str(full_ai_response)[:500] if full_ai_response else 'None'}...")
        
        # Send final completion with full AI response
        completion_data = {
            "ticker": ticker,
            "remarks": remarks,
            "results": results_dict,
            "full_ai_response": full_ai_response,
            "ai_error": ai_error
        }
        
        logger.info(f"=== Sending completion to WebSocket ===")
        logger.info(f"Completion data keys: {list(completion_data.keys())}")
        logger.info(f"Results in completion_data: {len(completion_data.get('results', {}))} parameters")
        
        await websocket.send_json({
            "type": "completed",
            "data": completion_data
        })
        
        logger.info(f"=== Successfully sent completion message to UI ===")
        
    except Exception as e:
        logger.error(f"Error in AI analysis for {ticker}: {e}")
        # Fallback to legacy
        await _run_single_ticker_legacy_analysis(ticker, selected_parameters, websocket, config)


async def _run_single_ticker_legacy_analysis(
    ticker: str,
    selected_parameters: List[str],
    websocket: WebSocket,
    config: Config,
):
    """Run single ticker analysis using legacy individual analysers."""
    analysers = load_selected_analysers(config, selected_parameters)
    
    if not analysers:
        await websocket.send_json({
            "type": "error",
            "data": {"message": "No valid parameters selected"}
        })
        return
    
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
            },
            "full_ai_response": None,
            "ai_error": False
        }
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
        
        # Check if we should use AI one-shot analysis
        use_ai = should_use_ai_one_shot(config)

        if not selected_parameters:
            job_manager.update_status(job_id, status="failed", error="No valid parameters selected")
            return

        if use_ai:
            # Use AI one-shot analysis (sequential processing)
            await _run_bulk_ai_analysis(tickers, selected_parameters, job_id, config)
        else:
            # Use legacy individual analyser approach
            await _run_bulk_legacy_analysis(tickers, selected_parameters, job_id, config)

    except Exception as e:
        logger.error(f"Error in bulk analysis: {e}")
        job_manager.update_status(job_id, status="failed", error=str(e))


async def _run_bulk_ai_analysis(
    tickers: List[str],
    selected_parameters: List[str],
    job_id: str,
    config: Config,
):
    """Run bulk analysis using AI service (sequential processing)."""
    ai_service = get_ai_service(config)
    
    if not ai_service:
        # Fallback to legacy if AI service unavailable
        logger.warning("AI service unavailable, falling back to legacy analysis")
        await _run_bulk_legacy_analysis(tickers, selected_parameters, job_id, config)
        return
    
    # Process each ticker sequentially (one AI call per ticker)
    for i, ticker in enumerate(tickers):
        job_manager.update_status(
            job_id,
            current_ticker=ticker,
            completed_tickers=i
        )
        
        try:
            logger.info(f"Starting AI analysis for {ticker} ({i+1}/{len(tickers)})")
            
            # Run AI analysis
            parameter_results, overall_summary, full_ai_response, ai_error = await ai_service.analyze_ticker(
                ticker, selected_parameters
            )
            
            # Convert ParameterResult objects to dict format
            results_dict = {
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
                for k, v in parameter_results.items()
            }
            
            # Generate remarks from overall summary or parameter results
            remarks = overall_summary if overall_summary else "Analysis completed"
            
            # Create TickerReport for date_scored
            ticker_report = TickerReport(
                ticker=ticker,
                parameters=parameter_results,
                remarks=remarks
            )
            
            # Add result with full AI response and error flag
            job_manager.add_result(job_id, {
                "ticker": ticker,
                "company_name": None,
                "parameters": results_dict,
                "remarks": remarks,
                "date_scored": str(ticker_report.date_scored),
                "full_ai_response": full_ai_response,
                "ai_error": ai_error
            })
            
            logger.info(f"Completed AI analysis for {ticker}")
            
        except Exception as e:
            logger.error(f"Error analyzing {ticker}: {e}")
            # Add error result but continue with other tickers
            job_manager.add_result(job_id, {
                "ticker": ticker,
                "company_name": None,
                "parameters": {},
                "remarks": f"Error: {str(e)[:200]}",
                "date_scored": str(datetime.now()),
                "full_ai_response": None,
                "ai_error": True
            })
    
    # Mark as completed
    job_manager.update_status(
        job_id,
        status="completed",
        completed_tickers=len(tickers)
    )


async def _run_bulk_legacy_analysis(
    tickers: List[str],
    selected_parameters: List[str],
    job_id: str,
    config: Config,
):
    """Run bulk analysis using legacy individual analysers."""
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
                ).date_scored),
                "full_ai_response": None,
                "ai_error": False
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

