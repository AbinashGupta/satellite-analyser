# Satellite Analyser - AI Stock Analysis System

An AI-powered stock analysis system for generating short-term (3-6 month) investment signals. The system analyzes 11 key parameters for each stock ticker and generates actionable reports with flags (-1/0/+1) and evidence.

## Features

- **Modular Architecture**: Each parameter is an independent, reusable module
- **Clear Signals**: Each parameter returns discrete flags (-1, 0, +1) with explanations
- **Evidence-Based**: All decisions backed by cited sources (URLs, filenames, message IDs)
- **Dual Output**: CSV for data processing + HTML for human readability
- **AI-Powered**: Uses OpenRouter (GPT-4o) with keyword-based fallbacks
- **RAG Support**: PDF research reports indexed using ChromaDB

## Parameters Analyzed

1. **Sector Analysis**: Detect sector headwinds or tailwinds
2. **Orderbook Changes**: New orders or orderbook changes
3. **Recent Results**: Most recent quarterly results analysis
4. **Upcoming Results**: Flag if results expected within 2 weeks
5. **Telegram Sentiment**: Gauge sentiment from Telegram discussions
6. **TechnoFunda Reports**: Extract signals from research reports
7. **Promoter Holding**: Detect promoter shareholding changes
8. **Corporate Governance**: Detect governance issues
9. **Geography Expansion**: New market/geography expansion
10. **Product Launch**: New product launches

## Installation

### Prerequisites

- Python 3.11+
- Poetry (recommended) or pip

### Setup with Poetry

```bash
# Clone the repository
git clone <repo-url>
cd satellite-analyser

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

### Setup with pip

```bash
# Clone the repository
git clone <repo-url>
cd satellite-analyser

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

1. Copy example configuration files:

```bash
cp config.yaml.example config.yaml
cp .env.example .env
```

2. Edit `.env` with your API keys:

```bash
# Required
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Optional for Telegram collection
TELEGRAM_API_ID=your_telegram_api_id
TELEGRAM_API_HASH=your_telegram_api_hash
TELEGRAM_PHONE=your_phone_number
```

3. Edit `config.yaml` as needed (Telegram channels, PDF folder, etc.)

## Usage

### Web UI (Recommended)

The system now includes a modern web interface with real-time analysis:

```bash
# Start both backend and frontend
bash scripts/start_dev.sh

# Or start separately:
bash scripts/start_backend.sh  # Backend on http://localhost:8000
bash scripts/start_frontend.sh # Frontend on http://localhost:3000
```

Then open http://localhost:3000 in your browser.

**Features:**
- Single ticker analysis with real-time WebSocket updates
- Bulk CSV upload for multiple tickers
- Interactive parameter selection
- Live progress tracking
- Downloadable CSV and HTML reports

### CLI Usage

```bash
# Analyze specific tickers
python -m core.runner --tickers "RELIANCE,TCS,INFY"

# Analyze tickers from CSV file
python -m core.runner --tickers tickers.csv

# Dry run (no reports saved)
python -m core.runner --tickers "RELIANCE" --dry-run

# Specify custom config
python -m core.runner --tickers "RELIANCE" --config custom_config.yaml
```

### CSV Input Format

Create a CSV file with tickers:

```csv
ticker,company_name
RELIANCE,Reliance Industries
TCS,Tata Consultancy Services
INFY,Infosys
```

### Output

The system generates:

1. **CSV Report**: `data/reports/report_YYYYMMDD_HHMMSS.csv`
   - Structured data with all flags and explanations
   
2. **HTML Report**: `data/reports/report_YYYYMMDD_HHMMSS.html`
   - Beautiful, human-readable report with color-coded flags
   
3. **Evidence JSON**: `data/evidence/{ticker}_YYYYMMDD_HHMMSS.json`
   - Detailed evidence for each parameter

## Project Structure

```
satellite-analyser/
├── backend/                    # FastAPI backend (NEW)
│   ├── api/                    # REST + WebSocket endpoints
│   ├── services/               # Job manager, analysis service
│   ├── models/                 # API request/response models
│   └── main.py                 # FastAPI app
│
├── frontend/                   # React web UI (NEW)
│   ├── src/
│   │   ├── components/         # Reusable components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API & WebSocket clients
│   │   └── App.js              # Main app with routing
│   └── package.json
│
├── core/                       # Core modules
│   ├── runner.py              # Main CLI orchestrator
│   ├── report_writer.py       # Report generation
│   └── types.py               # Pydantic models
│
├── collectors/                 # Data collectors
│   ├── news_collector.py      # News scraping
│   ├── telegram_collector.py  # Telegram messages
│   ├── pdf_collector.py       # PDF extraction
│   ├── earnings_collector.py  # Earnings dates (skeleton)
│   └── promoter_collector.py  # Promoter data (skeleton)
│
├── parameters/                 # Parameter analysers
│   ├── base_parameter.py      # Abstract base class
│   ├── sector_analyser.py
│   ├── orderbook_analyser.py
│   ├── recent_results_analyser.py
│   ├── upcoming_results_analyser.py
│   ├── telegram_sentiment_analyser.py
│   ├── technofunda_research_report_analyser.py
│   ├── promoter_holding_analyser.py
│   ├── corporate_governance_analyser.py
│   ├── geography_expansion_analyser.py
│   └── product_launch_analyser.py
│
├── nlp/                        # NLP/AI modules
│   ├── llm_clients.py         # OpenRouter client
│   └── rag_indexer.py         # RAG for PDFs
│
├── data/                       # Data directories
│   ├── research/technofunda/  # PDF reports (not in git)
│   ├── cache/                 # Cached responses
│   ├── reports/               # Generated reports
│   └── evidence/              # Evidence JSON files
│
└── tests/                      # Test suite
    ├── conftest.py
    ├── test_collectors/
    ├── test_parameters/
    └── test_integration.py
```

## TechnoFunda PDF Reports

Place your TechnoFunda research PDF reports in `data/research/technofunda/`. The system will:

1. Extract text from PDFs
2. Build a RAG index using ChromaDB
3. Query for ticker-specific information
4. Extract ratings and recommendations

**Note**: PDFs are not committed to git (see `.gitignore`).

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_integration.py
```

### Code Quality

```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy core/ parameters/ collectors/
```

## Architecture

### Parameter Analysis Flow

1. **Data Collection**: Each parameter uses appropriate collectors (news, Telegram, PDFs, etc.)
2. **AI Analysis**: Text analyzed using OpenRouter LLM with fallback to keyword-based analysis
3. **Flag Generation**: LLM extracts flag (-1/0/+1) with explanation and confidence
4. **Evidence Collection**: Source URLs, filenames, message IDs collected as evidence

### LLM Integration

- **Primary**: OpenRouter API (GPT-4o)
- **Fallback**: Keyword-based sentiment analysis
- **Retries**: Configurable retry logic with timeout
- **Cost Control**: Caching and rate limiting built-in

### RAG System

- **Vector Store**: ChromaDB (persistent)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Chunking**: 500 characters with 50-character overlap
- **Query**: Semantic search for ticker mentions

## Skeleton Modules

Two collectors are implemented as skeletons (data sources TBD):

1. **earnings_collector.py**: Returns placeholder data for earnings dates
2. **promoter_collector.py**: Returns placeholder data for promoter holdings

These need real data sources to be implemented in the future (Screener.in, BSE/NSE APIs, etc.).

## Troubleshooting

### No news collected

- Check internet connection
- Verify Google News RSS is accessible
- Check cache folder permissions

### Telegram not working

- Ensure Telegram credentials are set in `.env`
- Run once interactively to authenticate
- Check `telegram_session` file is created

### PDF extraction fails

- Ensure PyMuPDF is installed: `pip install PyMuPDF`
- Check PDF files are in correct folder
- Verify PDFs are not password-protected

### LLM calls failing

- Verify `OPENROUTER_API_KEY` is set in `.env`
- Check API key is valid and has credits
- System will fallback to keyword-based analysis

## License

[Your License Here]

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## Disclaimer

This is an analysis tool, not investment advice. Users are responsible for their own investment decisions. No guarantee of accuracy or returns is provided.

## Support

For issues and questions, please open an issue on GitHub.

