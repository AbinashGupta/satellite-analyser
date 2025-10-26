# AI Stock Analysis System - Complete Implementation Plan & Prompt

## Executive Summary

This document provides a comprehensive plan and prompt for building an AI-assisted stock analysis pipeline for short-term (3-6 month) investment signals. The system analyzes 11 key parameters for each stock ticker and generates actionable reports with flags (-1/0/+1) and evidence.

The architecture is modular, with each parameter having its own dedicated analyzer module that orchestrates data collection and AI-powered analysis. The system uses OpenRouter (GPT-4o) for LLM calls with keyword-based fallbacks, and generates both CSV and HTML reports.

---

## Project Goals

1. **Modular Architecture**: Each parameter is an independent, reusable module
2. **Clear Signals**: Each parameter returns discrete flags (-1, 0, +1) with explanations
3. **Evidence-Based**: All decisions backed by cited sources (URLs, filenames, message IDs)
4. **On-Demand Execution**: Triggered manually, no polling/scheduling in Phase 1
5. **Dual Output**: CSV for data processing + HTML for human readability
6. **Extensible Design**: Easy to add new parameters or data sources

---

## Complete Folder Structure

```
satellite-analyser/
├── README.md
├── FUNCTIONAL_REQUIREMENTS.md
├── pyproject.toml                 # Poetry config with all dependencies
├── config.yaml.example            # Configuration template
├── .env.example                   # Environment variables template
├── .gitignore                     # Git ignore rules
│
├── core/
│   ├── __init__.py
│   ├── runner.py                  # Main orchestrator CLI
│   ├── report_writer.py           # CSV + HTML report generation
│   └── types.py                   # Common Pydantic models
│
├── collectors/
│   ├── __init__.py
│   ├── news_collector.py          # Fetch news from web
│   ├── earnings_collector.py      # Fetch quarterly results dates (skeleton)
│   ├── telegram_collector.py      # Fetch Telegram channel messages
│   ├── pdf_collector.py           # Extract text from PDF reports
│   └── promoter_collector.py      # Fetch promoter holding data (skeleton)
│
├── parameters/
│   ├── __init__.py
│   ├── base_parameter.py                        # Abstract base class
│   ├── sector_analyser.py                       # Param 1: Sector analysis
│   ├── orderbook_analyser.py                    # Param 2: Orderbook/new orders
│   ├── recent_results_analyser.py               # Param 3: Recent quarterly results
│   ├── upcoming_results_analyser.py             # Param 4: Upcoming results (2 weeks)
│   ├── telegram_sentiment_analyser.py           # Param 5: Telegram discussions
│   ├── technofunda_research_report_analyser.py  # Param 6: TechnoFunda reports
│   ├── promoter_holding_analyser.py             # Param 7: Promoter holding changes
│   ├── corporate_governance_analyser.py         # Param 8: Governance issues
│   ├── geography_expansion_analyser.py          # Param 9: Geography expansion
│   └── product_launch_analyser.py               # Param 10: Product launches
│
├── nlp/
│   ├── __init__.py
│   ├── rag_indexer.py             # RAG for PDF documents (ChromaDB/FAISS)
│   └── llm_clients.py             # OpenRouter client (GPT-4o default)
│
├── data/
│   ├── research/
│   │   └── technofunda/           # User-supplied PDFs (NOT in git)
│   ├── cache/                     # Cached API responses
│   ├── reports/                   # Generated CSV and HTML reports
│   └── evidence/                  # JSON evidence per ticker per run
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # Pytest fixtures
│   ├── test_collectors/
│   │   ├── __init__.py
│   │   ├── test_news_collector.py
│   │   ├── test_telegram_collector.py
│   │   └── test_pdf_collector.py
│   ├── test_parameters/
│   │   ├── __init__.py
│   │   ├── test_sector_analyser.py
│   │   ├── test_orderbook_analyser.py
│   │   └── test_corporate_governance_analyser.py
│   └── test_integration.py        # End-to-end pipeline test
│
└── scripts/
    ├── example_run.sh             # Demo with cached data
    └── setup_env.sh               # Environment setup helper
```

---

## Tech Stack

### Core Technologies
- **Python**: 3.11+
- **Package Manager**: Poetry (preferred) or pip with requirements.txt
- **Configuration**: `pydantic` for models, `python-dotenv` for env vars
- **CLI**: `typer` for command-line interface
- **Logging**: `loguru` for structured logging

### Data & Web
- **Data Processing**: `pandas` for dataframes
- **HTTP**: `requests` for API calls, `httpx` for async
- **News Scraping**: `newspaper3k`, `beautifulsoup4`, `feedparser`
- **Finance Data**: `yfinance` (for basic stock data)

### Messaging & Documents
- **Telegram**: `telethon` for Telegram API
- **PDFs**: `PyMuPDF` (fitz) for PDF text extraction

### AI & NLP
- **LLM Integration**: Direct OpenRouter API calls (GPT-4o default)
- **Embeddings**: `sentence-transformers` or OpenAI embeddings
- **Vector Store**: `chromadb` or `faiss-cpu`
- **LangChain**: Optional, light usage for RAG orchestration

### Testing & Quality
- **Testing**: `pytest`, `pytest-asyncio`
- **Code Quality**: `black`, `flake8`, `mypy`

---

## Configuration Structure

### config.yaml.example
```yaml
# LLM Configuration
llm:
  provider: openrouter
  default_model: openai/gpt-4o
  api_base: https://openrouter.ai/api/v1
  fallback_to_keywords: true
  max_retries: 3
  timeout: 30

# News Collection
news:
  backends:
    - google_rss
    - newspaper3k
  lookback_days: 30
  max_articles: 50

# Telegram Configuration
telegram:
  channels:
    - channel_name_1
    - channel_name_2
  lookback_days: 14
  max_messages: 100

# PDF Research Reports
pdfs:
  technofunda_folder: data/research/technofunda
  enable_rag: true
  embedding_model: sentence-transformers/all-MiniLM-L6-v2

# Data Collection
collectors:
  lookback_days: 30
  cache_enabled: true
  cache_ttl_hours: 24

# Output Configuration
output:
  reports_folder: data/reports
  evidence_folder: data/evidence
  generate_html: true
  generate_csv: true

# Execution
execution:
  parallel: false
  dry_run: false
```

### .env.example
```bash
# OpenRouter API Key
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Telegram Credentials
TELEGRAM_API_ID=your_telegram_api_id
TELEGRAM_API_HASH=your_telegram_api_hash
TELEGRAM_PHONE=your_phone_number

# Optional: NewsAPI (if using)
NEWS_API_KEY=your_newsapi_key_here

# Optional: Alternative embedding providers
OPENAI_API_KEY=your_openai_key_for_embeddings
```

---

## Core Data Models (core/types.py)

```python
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class NewsItem(BaseModel):
    """Represents a news article"""
    title: str
    url: str
    published_at: datetime
    source: str
    snippet: str
    full_text: Optional[str] = None
    
class TelegramMessage(BaseModel):
    """Represents a Telegram message"""
    message_id: int
    channel: str
    date: datetime
    text: str
    permalink: str
    views: Optional[int] = None

class PDFDocument(BaseModel):
    """Represents a PDF research report"""
    filename: str
    text: str
    num_pages: int
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
class Evidence(BaseModel):
    """Evidence supporting a parameter decision"""
    source_type: str  # 'news', 'telegram', 'pdf', 'filing'
    source_id: str    # URL, message ID, filename, filing ID
    snippet: str      # Brief excerpt
    relevance_score: Optional[float] = None

class ParameterResult(BaseModel):
    """Result from a parameter analysis"""
    parameter_name: str
    flag: int  # -1, 0, or +1
    explanation: str = Field(max_length=240)
    evidence: List[Evidence]
    confidence: Optional[float] = None
    
class TickerReport(BaseModel):
    """Complete analysis report for a ticker"""
    ticker: str
    company_name: Optional[str]
    date_scored: datetime
    parameters: Dict[str, ParameterResult]
    remarks: str  # Combined human-readable summary
    
class Config(BaseModel):
    """Application configuration"""
    llm: Dict[str, Any]
    news: Dict[str, Any]
    telegram: Dict[str, Any]
    pdfs: Dict[str, Any]
    collectors: Dict[str, Any]
    output: Dict[str, Any]
    execution: Dict[str, Any]
```

---

## Parameter Analysis Architecture

### Base Parameter Class (parameters/base_parameter.py)

```python
from abc import ABC, abstractmethod
from core.types import ParameterResult, Config

class BaseParameter(ABC):
    """Abstract base class for all parameter analysers"""
    
    def __init__(self, config: Config):
        self.config = config
        
    @property
    @abstractmethod
    def parameter_name(self) -> str:
        """Return the parameter name"""
        pass
    
    @abstractmethod
    async def analyse(self, ticker: str, company_name: Optional[str] = None) -> ParameterResult:
        """
        Analyse the parameter for a given ticker.
        
        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name for better search
            
        Returns:
            ParameterResult with flag, explanation, and evidence
        """
        pass
    
    def _create_result(self, flag: int, explanation: str, evidence: List[Evidence]) -> ParameterResult:
        """Helper to create a ParameterResult"""
        return ParameterResult(
            parameter_name=self.parameter_name,
            flag=flag,
            explanation=explanation,
            evidence=evidence
        )
```

---

## Parameter Specifications

### 1. Sector Analyser (parameters/sector_analyser.py)

**Purpose**: Detect sector headwinds or tailwinds

**Flag Values**:
- `+1`: Sector experiencing tailwinds (positive trends, growth, government support)
- `0`: No clear sector signal
- `-1`: Sector experiencing headwinds (regulatory issues, declining demand)

**Data Sources**: News articles about the sector

**Analysis Method**:
1. Collect news about the company's sector (last 30 days)
2. Use LLM to classify sentiment and detect themes
3. Keyword fallback: "growth", "demand", "stimulus" vs "decline", "regulatory", "ban"

**Example Evidence**: 
- "Steel sector sees 15% demand growth in Q3 2025" (Economic Times, url)

---

### 2. Orderbook Analyser (parameters/orderbook_analyser.py)

**Purpose**: Detect new orders or orderbook changes

**Flag Values**:
- `+1`: New large order(s) or positive orderbook news
- `0`: No significant orderbook news
- `-1`: Order cancellations or negative orderbook news

**Data Sources**: News articles mentioning orders, contracts, wins

**Analysis Method**:
1. Search news for keywords: "order", "contract", "wins", "awarded"
2. Use LLM to extract order value and sentiment
3. Flag positive if significant orders found

**Example Evidence**:
- "Company X bags ₹500cr order from Government" (Business Standard, url)

---

### 3. Recent Results Analyser (parameters/recent_results_analyser.py)

**Purpose**: Analyse the most recent quarterly results

**Flag Values**:
- `+1`: Good results (revenue growth, profit growth, beat estimates)
- `0`: No recent results or neutral results
- `-1`: Bad results (revenue decline, losses, miss estimates)

**Data Sources**: 
- Results announcement dates (earnings_collector)
- News about results
- Results documents (if available)

**Analysis Method**:
1. Check if results declared in last 45 days
2. Fetch news about results
3. Use LLM to assess if results are positive/negative
4. Look for YoY growth, QoQ growth, analyst reactions

**Example Evidence**:
- "Q2 results show 25% YoY revenue growth" (url)

---

### 4. Upcoming Results Analyser (parameters/upcoming_results_analyser.py)

**Purpose**: Flag if results expected within next 2 weeks

**Flag Values**:
- `+1`: Results expected within 2 weeks
- `0`: No results expected within 2 weeks

**Data Sources**: 
- Earnings calendar (earnings_collector)
- Company announcements

**Analysis Method**:
1. Check earnings calendar for next result date
2. If within 14 days, return +1

**Example Evidence**:
- "Results scheduled for 2025-10-25" (BSE announcement)

---

### 5. Telegram Sentiment Analyser (parameters/telegram_sentiment_analyser.py)

**Purpose**: Gauge sentiment from Telegram channel discussions

**Flag Values**:
- `+1`: Positive chatter, high engagement, bullish sentiment
- `0`: No mentions or neutral sentiment
- `-1`: Negative chatter, bearish sentiment

**Data Sources**: Configured Telegram channels

**Analysis Method**:
1. Fetch messages mentioning ticker/company (last 14 days)
2. Use LLM to assess sentiment
3. Consider message frequency (velocity)

**Example Evidence**:
- "10 mentions in #stocks channel, avg sentiment: positive" (telegram links)

---

### 6. TechnoFunda Research Report Analyser (parameters/technofunda_research_report_analyser.py)

**Purpose**: Extract signals from paid TechnoFunda research reports

**Flag Values**:
- `+1`: Report has positive/bullish view
- `0`: No report found or neutral view
- `-1`: Report has negative/bearish view

**Data Sources**: PDF files in data/research/technofunda/

**Analysis Method**:
1. Use pdf_collector to extract text
2. Use rag_indexer to find relevant passages about ticker
3. Use LLM to assess recommendation (buy/hold/sell)

**Example Evidence**:
- "Target price ₹450, rating: BUY" (TechnoFunda_Report_Jan2025.pdf, page 12)

---

### 7. Promoter Holding Analyser (parameters/promoter_holding_analyser.py)

**Purpose**: Detect promoter shareholding changes

**Flag Values**:
- `+1`: Promoter holding increased
- `0`: No change or data not available
- `-1`: Promoter holding decreased

**Data Sources**: 
- Exchange filings (promoter_collector - skeleton)
- News about promoter transactions

**Analysis Method**:
1. Fetch latest promoter holding data
2. Compare with previous quarter
3. Flag increase/decrease

**Example Evidence**:
- "Promoter holding increased from 52% to 54.5%" (BSE filing)

---

### 8. Corporate Governance Analyser (parameters/corporate_governance_analyser.py)

**Purpose**: Detect corporate governance issues

**Flag Values**:
- `0`: No governance issues detected
- `-1`: Governance issues found

**Data Sources**: News articles

**Analysis Method**:
1. Search news for keywords: "investigation", "fraud", "audit", "penalty", "SEBI", "suspension"
2. Use LLM to confirm if genuine governance issue
3. Flag negative if confirmed

**Example Evidence**:
- "SEBI probes accounting irregularities" (url)

---

### 9. Geography Expansion Analyser (parameters/geography_expansion_analyser.py)

**Purpose**: Detect new market/geography expansion

**Flag Values**:
- `+1`: New geography expansion detected
- `0`: No expansion detected

**Data Sources**: News articles

**Analysis Method**:
1. Search news for keywords: "expansion", "new market", "enters", "subsidiary", "international"
2. Use LLM to confirm genuine expansion
3. Flag positive if confirmed

**Example Evidence**:
- "Company enters Middle East market with new subsidiary" (url)

---

### 10. Product Launch Analyser (parameters/product_launch_analyser.py)

**Purpose**: Detect new product launches

**Flag Values**:
- `+1`: New product launch detected
- `0`: No product launch detected

**Data Sources**: News articles

**Analysis Method**:
1. Search news for keywords: "launch", "introduces", "unveils", "new product"
2. Use LLM to confirm genuine product launch
3. Flag positive if confirmed

**Example Evidence**:
- "Company unveils new AI-powered platform" (url)

---

## Collector Specifications

### news_collector.py
- Fetch news from Google News RSS, direct scraping
- Filter by ticker/company name keywords
- Return list of NewsItem objects
- Cache responses (24 hour TTL)

### telegram_collector.py
- Use Telethon to connect to Telegram
- Scan configured channels for ticker mentions
- Return list of TelegramMessage objects
- Handle rate limits

### pdf_collector.py
- Scan data/research/technofunda/ folder
- Extract text using PyMuPDF
- Return list of PDFDocument objects
- Handle OCR if needed

### earnings_collector.py
- **Skeleton only** - placeholder for future implementation
- Should return dict with last_result_date and next_result_date
- Document that specific source needs to be chosen later

### promoter_collector.py
- **Skeleton only** - placeholder for future implementation  
- Should return promoter holding percentage and change
- Document that specific source needs to be chosen later

---

## NLP/LLM Integration

### llm_clients.py

```python
class OpenRouterClient:
    """Client for OpenRouter API"""
    
    def __init__(self, api_key: str, model: str = "openai/gpt-4o"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://openrouter.ai/api/v1"
    
    async def analyze_text(self, prompt: str, context: str) -> str:
        """
        Send text to LLM for analysis
        
        Args:
            prompt: Analysis instruction
            context: Text to analyze
            
        Returns:
            LLM response
        """
        # Implementation using requests/httpx
        pass
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment with fallback to keyword-based"""
        try:
            # Try LLM-based sentiment
            response = self._call_llm(text)
            return response
        except Exception as e:
            # Fallback to keyword-based
            return self._keyword_sentiment(text)
    
    def _keyword_sentiment(self, text: str) -> Dict[str, Any]:
        """Keyword-based sentiment fallback"""
        positive_keywords = ["growth", "increase", "positive", "strong", "buy"]
        negative_keywords = ["decline", "loss", "negative", "weak", "sell"]
        # Simple scoring logic
        pass
```

### rag_indexer.py

```python
class RAGIndexer:
    """RAG system for PDF document querying"""
    
    def __init__(self, vector_store: str = "chromadb"):
        self.vector_store = vector_store
        self.index = None
    
    def index_documents(self, documents: List[PDFDocument]):
        """Build embeddings index from PDF documents"""
        pass
    
    def query(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query the index for relevant passages
        
        Args:
            query: Search query (e.g., "What is the view on ticker XYZ?")
            top_k: Number of results to return
            
        Returns:
            List of relevant passages with metadata
        """
        pass
```

---

## Runner Orchestration (core/runner.py)

```python
import typer
from typing import List, Optional
import pandas as pd
from pathlib import Path

app = typer.Typer()

@app.command()
def run(
    tickers: str = typer.Option(..., "--tickers", help="Comma-separated ticker list or path to CSV"),
    config: Path = typer.Option("config.yaml", "--config", help="Path to config file"),
    output: Path = typer.Option("data/reports", "--output", help="Output directory"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run without saving reports"),
):
    """
    Run stock analysis pipeline for given tickers
    
    Example:
        python -m core.runner --tickers "RELIANCE,TCS,INFY" --config config.yaml
    """
    # 1. Load configuration
    # 2. Parse ticker list
    # 3. Dynamically load all parameter analysers
    # 4. For each ticker:
    #    - Run all parameter analysers
    #    - Collect results
    # 5. Aggregate into DataFrame
    # 6. Generate CSV and HTML reports
    # 7. Save evidence JSON files
    pass

def load_parameter_analysers(config: Config) -> List[BaseParameter]:
    """Dynamically load all parameter analyser modules"""
    # Import all parameter modules
    # Instantiate each with config
    # Return list of analysers
    pass

async def analyze_ticker(ticker: str, analysers: List[BaseParameter]) -> TickerReport:
    """Run all parameter analysers for a ticker"""
    results = {}
    for analyser in analysers:
        result = await analyser.analyse(ticker)
        results[analyser.parameter_name] = result
    
    # Generate remarks
    remarks = generate_remarks(results)
    
    return TickerReport(
        ticker=ticker,
        date_scored=datetime.now(),
        parameters=results,
        remarks=remarks
    )

def generate_remarks(results: Dict[str, ParameterResult]) -> str:
    """Generate human-readable remarks from parameter results"""
    remarks = []
    for param_name, result in results.items():
        if result.flag != 0:
            evidence_str = "; ".join([e.source_id for e in result.evidence[:2]])
            remarks.append(f"- {param_name}: {result.flag:+d} ({result.explanation}; sources: {evidence_str})")
    return "\n".join(remarks)

if __name__ == "__main__":
    app()
```

---

## Report Writer (core/report_writer.py)

### CSV Output Format
```
ticker,company_name,date_scored,sector_flag,orderbook_flag,recent_results_flag,upcoming_results_flag,telegram_flag,technofunda_flag,promoter_change_flag,corp_gov_flag,geography_expansion_flag,product_launch_flag,remarks
```

### HTML Report Features
- Responsive table layout
- Color-coded flags (green: +1, yellow: 0, red: -1)
- Expandable evidence sections
- Timestamp and metadata
- Export to PDF option (bonus)

```python
def write_csv_report(reports: List[TickerReport], output_path: Path):
    """Write CSV report"""
    df = pd.DataFrame([
        {
            'ticker': r.ticker,
            'company_name': r.company_name,
            'date_scored': r.date_scored,
            'sector_flag': r.parameters['sector'].flag,
            'orderbook_flag': r.parameters['orderbook'].flag,
            # ... all other flags
            'remarks': r.remarks
        }
        for r in reports
    ])
    df.to_csv(output_path, index=False)

def write_html_report(reports: List[TickerReport], output_path: Path):
    """Write HTML report with styling"""
    # Generate HTML with Bootstrap/Tailwind
    # Color-coded flags
    # Interactive elements
    pass
```

---

## Testing Strategy

### Unit Tests
- Test each collector with cached/mock data
- Test each parameter analyser with sample inputs
- Test LLM client with mock responses
- Test RAG indexer with sample PDFs

### Integration Tests
- End-to-end pipeline test with 3 sample tickers
- Use cached data for all collectors
- Assert expected flags and evidence

### Fixtures (tests/conftest.py)
```python
@pytest.fixture
def sample_news_items():
    """Sample news data for testing"""
    return [
        NewsItem(
            title="Company X wins $100M order",
            url="https://example.com/news1",
            published_at=datetime.now(),
            source="Business Standard",
            snippet="Company X announced..."
        )
    ]

@pytest.fixture
def sample_config():
    """Sample configuration for testing"""
    return Config(...)
```

---

## Development Workflow

### Setup
```bash
# Clone repository
git clone <repo-url>
cd satellite-analyser

# Setup with Poetry
poetry install

# Or with pip
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy and configure
cp config.yaml.example config.yaml
cp .env.example .env
# Edit .env with your API keys

# Create data directories
mkdir -p data/research/technofunda
mkdir -p data/cache
mkdir -p data/reports
mkdir -p data/evidence
```

### Running
```bash
# Run analysis for specific tickers
python -m core.runner --tickers "RELIANCE,TCS,INFY"

# Dry run mode
python -m core.runner --tickers "RELIANCE" --dry-run

# Run tests
pytest tests/

# Code quality checks
black .
flake8 .
mypy core/ parameters/ collectors/
```

---

## Dependencies (pyproject.toml / requirements.txt)

```toml
[tool.poetry.dependencies]
python = "^3.11"
pandas = "^2.1.0"
pydantic = "^2.4.0"
requests = "^2.31.0"
httpx = "^0.25.0"
python-dotenv = "^1.0.0"
typer = "^0.9.0"
loguru = "^0.7.0"

# Web scraping
newspaper3k = "^0.2.8"
beautifulsoup4 = "^4.12.0"
feedparser = "^6.0.10"
lxml = "^4.9.0"

# Finance
yfinance = "^0.2.28"

# Telegram
telethon = "^1.32.0"

# PDFs
PyMuPDF = "^1.23.0"

# NLP/AI
sentence-transformers = "^2.2.0"
chromadb = "^0.4.0"
# or faiss-cpu = "^1.7.4"
langchain = "^0.0.300"

# Testing
pytest = "^7.4.0"
pytest-asyncio = "^0.21.0"

# Code quality
black = "^23.9.0"
flake8 = "^6.1.0"
mypy = "^1.5.0"
```

---

## Phase 2 Roadmap

Future enhancements to consider:

1. **Enhanced RAG System**
   - Multi-document reasoning
   - Citation quality scoring
   - PDF OCR for scanned documents

2. **Backtesting Framework**
   - Historical signal accuracy
   - Performance metrics
   - Strategy optimization

3. **Streamlit Dashboard**
   - Interactive parameter tuning
   - Real-time analysis
   - Visualization charts

4. **Weekly Breakout Detector**
   - Technical analysis integration
   - Volume spike detection
   - Price momentum signals

5. **Automated Polling**
   - Scheduled pipeline runs
   - Change detection and alerts
   - Telegram/Email notifications

6. **Additional Data Sources**
   - Implement specific APIs for earnings/promoter data
   - Screener.in integration
   - BSE/NSE direct APIs
   - Twitter/X sentiment analysis

7. **Portfolio Management**
   - Track multiple portfolios
   - Position sizing recommendations
   - Risk assessment

---

## Legal & Ethics

1. **Respect Data Sources**
   - Honor robots.txt
   - Follow API rate limits
   - Cache responses to minimize load

2. **Paid Content**
   - Do NOT commit TechnoFunda PDFs to git
   - Reference local filenames only
   - Provide short paraphrased extracts in remarks

3. **Disclaimers**
   - This is analysis tool, not investment advice
   - Users responsible for their own investment decisions
   - No guarantee of accuracy or returns

---

## AI Implementation Prompt for Cursor

**You are an expert Python developer building a modular stock analysis system.**

### Task
Implement the complete folder structure and all modules as specified in this document.

### Requirements
1. Follow the exact folder structure provided
2. Implement all 10 parameter analysers inheriting from BaseParameter
3. Create all collector modules (use skeletons where data sources TBD)
4. Build OpenRouter LLM client with keyword fallbacks
5. Implement RAG indexer for PDF documents
6. Create runner CLI with typer
7. Generate both CSV and HTML reports
8. Write comprehensive tests with fixtures
9. Add proper type hints and docstrings throughout
10. Include example config files and setup scripts

### Coding Standards
- Use Python 3.11+ features (type hints, async/await)
- Follow PEP 8 style guide
- Add docstrings to all classes and functions
- Handle errors gracefully with proper logging
- Use pydantic for data validation
- Cache network responses for development

### Data Source Guidelines
- For earnings_collector and promoter_collector: Create skeleton classes with TODO comments
- Document that specific API/sources will be chosen later
- Use mock/cached data for testing

### Output
Provide fully runnable code for all modules, configuration files, tests, and documentation as specified in this plan.

---

## Summary Checklist

- [ ] All folder structure created
- [ ] core/types.py with Pydantic models
- [ ] parameters/base_parameter.py abstract class
- [ ] All 10 parameter analyser modules
- [ ] All 5 collector modules (with skeletons where needed)
- [ ] nlp/llm_clients.py with OpenRouter + fallback
- [ ] nlp/rag_indexer.py with ChromaDB/FAISS
- [ ] core/runner.py CLI orchestrator
- [ ] core/report_writer.py for CSV + HTML
- [ ] config.yaml.example and .env.example
- [ ] .gitignore with proper exclusions
- [ ] tests/ with unit and integration tests
- [ ] scripts/example_run.sh and setup_env.sh
- [ ] README.md with setup and usage instructions
- [ ] pyproject.toml or requirements.txt with dependencies

---

**End of Implementation Plan**

