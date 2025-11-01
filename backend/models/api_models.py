"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class ParameterInfo(BaseModel):
    """Information about an analysis parameter."""

    id: str
    name: str
    description: str
    enabled: bool = True


class AnalyzeRequest(BaseModel):
    """Request for bulk analysis (CSV)."""

    csv_data: str  # Base64 encoded CSV
    selected_parameters: List[str]


class SingleTickerRequest(BaseModel):
    """Request for single ticker analysis (WebSocket)."""

    ticker: str
    selected_parameters: List[str]


class WebSocketMessage(BaseModel):
    """WebSocket message format."""

    type: str  # 'started', 'parameter_progress', 'parameter_complete', 'completed', 'error'
    data: Dict[str, Any]


class JobStatus(BaseModel):
    """Job status for bulk analysis."""

    job_id: str
    status: str  # 'queued', 'running', 'completed', 'failed'
    progress: int  # 0-100
    current_ticker: Optional[str] = None
    total_tickers: int
    completed_tickers: int
    created_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None


class ParameterResultModel(BaseModel):
    """Parameter analysis result."""

    parameter_name: str
    flag: int
    explanation: str
    evidence: List[Dict[str, Any]]
    confidence: Optional[float] = None


class TickerResultModel(BaseModel):
    """Complete result for a ticker."""

    ticker: str
    company_name: Optional[str] = None
    parameters: Dict[str, ParameterResultModel]
    remarks: str
    date_scored: str
    full_ai_response: Optional[Dict[str, Any]] = None  # Complete JSON from AI agent
    ai_error: Optional[bool] = False  # True if AI call failed and fallback values used


class JobResults(BaseModel):
    """Results for a completed job."""

    job_id: str
    results: List[TickerResultModel]

