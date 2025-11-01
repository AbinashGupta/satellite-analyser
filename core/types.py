"""Core data models for the satellite-analyser system."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class NewsItem(BaseModel):
    """Represents a news article."""

    title: str
    url: str
    published_at: datetime
    source: str
    snippet: str
    full_text: Optional[str] = None


class TelegramMessage(BaseModel):
    """Represents a Telegram message."""

    message_id: int
    channel: str
    date: datetime
    text: str
    permalink: str
    views: Optional[int] = None


class PDFDocument(BaseModel):
    """Represents a PDF research report."""

    filename: str
    text: str
    num_pages: int
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Evidence(BaseModel):
    """Evidence supporting a parameter decision."""

    source_type: str  # 'news', 'telegram', 'pdf', 'filing'
    source_id: str  # URL, message ID, filename, filing ID
    snippet: str  # Brief excerpt
    relevance_score: Optional[float] = None


class ParameterResult(BaseModel):
    """Result from a parameter analysis."""

    parameter_name: str
    flag: int  # -1, 0, or +1
    explanation: str = Field(max_length=1500)  # Increased to support detailed analysis (100+ words)
    evidence: List[Evidence]
    confidence: Optional[float] = None


class TickerReport(BaseModel):
    """Complete analysis report for a ticker."""

    ticker: str
    company_name: Optional[str] = None
    date_scored: datetime
    parameters: Dict[str, ParameterResult]
    remarks: str  # Combined human-readable summary


class Config(BaseModel):
    """Application configuration."""

    llm: Dict[str, Any]
    local_llm: Dict[str, Any] = Field(default_factory=dict)
    sector_analysis: Dict[str, Any] = Field(default_factory=dict)
    news: Dict[str, Any]
    telegram: Dict[str, Any]
    pdfs: Dict[str, Any]
    collectors: Dict[str, Any]
    output: Dict[str, Any]
    execution: Dict[str, Any]
    openai: Dict[str, Any] = Field(default_factory=dict)  # OpenAI configuration for AI one-shot analysis
    analysis: Dict[str, Any] = Field(default_factory=dict)  # Analysis configuration (feature flags, etc.)

