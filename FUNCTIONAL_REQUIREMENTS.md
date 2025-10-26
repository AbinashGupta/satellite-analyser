# Functional Requirements

## Overview

This document specifies the functional requirements for the Satellite Analyser stock analysis system.

## Core Requirements

### FR-1: Parameter Analysis

**Priority**: Critical

The system shall analyze 10 parameters for each stock ticker:

1. Sector analysis
2. Orderbook changes
3. Recent quarterly results
4. Upcoming results (within 2 weeks)
5. Telegram sentiment
6. TechnoFunda research reports
7. Promoter holding changes
8. Corporate governance issues
9. Geography expansion
10. Product launches

Each parameter shall return:
- A flag: -1 (negative), 0 (neutral), +1 (positive)
- An explanation (max 240 characters)
- Evidence with sources (URLs, filenames, message IDs)
- Optional confidence score

### FR-2: Data Collection

**Priority**: Critical

The system shall collect data from:

1. **News Sources**
   - Google News RSS feeds
   - Web scraping with newspaper3k
   - Lookback period: Configurable (default 30 days)
   - Max articles: Configurable (default 50)

2. **Telegram Channels**
   - Configurable list of channels
   - Lookback period: Configurable (default 14 days)
   - Max messages: Configurable (default 100)

3. **PDF Documents**
   - Local folder of research reports
   - Text extraction with PyMuPDF
   - RAG indexing with ChromaDB

4. **Financial Data** (Skeleton)
   - Earnings dates (to be implemented)
   - Promoter holdings (to be implemented)

### FR-3: AI-Powered Analysis

**Priority**: Critical

The system shall:

1. Use OpenRouter API (GPT-4o) for text analysis
2. Implement keyword-based fallback for reliability
3. Extract structured information (flags, explanations)
4. Handle API failures gracefully
5. Support configurable retry logic

### FR-4: Report Generation

**Priority**: Critical

The system shall generate:

1. **CSV Reports**
   - One row per ticker
   - All parameter flags and explanations
   - Timestamp and metadata
   - Machine-readable format

2. **HTML Reports**
   - Color-coded flags (green/yellow/red)
   - Expandable details sections
   - Clickable evidence links
   - Print-friendly styling

3. **Evidence JSON**
   - Detailed evidence per ticker
   - All sources with metadata
   - Confidence scores
   - Structured for programmatic access

### FR-5: Configuration Management

**Priority**: High

The system shall support:

1. YAML configuration file
2. Environment variables for secrets
3. Configurable parameters:
   - LLM model and settings
   - Data collection settings
   - Output preferences
   - Execution options

### FR-6: Caching

**Priority**: High

The system shall:

1. Cache news articles (default 24 hours)
2. Cache Telegram messages (default 24 hours)
3. Cache LLM responses where appropriate
4. Support cache invalidation
5. Store cache in local filesystem

### FR-7: Command-Line Interface

**Priority**: High

The system shall provide CLI with:

1. Ticker list input (comma-separated or CSV file)
2. Config file specification
3. Output directory override
4. Dry-run mode
5. Help documentation

### FR-8: Error Handling

**Priority**: High

The system shall:

1. Log all errors with context
2. Continue processing other tickers on failure
3. Generate partial reports
4. Provide meaningful error messages
5. Support debug logging

## Non-Functional Requirements

### NFR-1: Performance

1. Process one ticker in < 2 minutes (with cache)
2. Support batch processing of 50+ tickers
3. Minimize redundant API calls
4. Use caching effectively

### NFR-2: Reliability

1. Graceful degradation (fallback to keywords)
2. Handle network failures
3. Retry failed API calls
4. Validate all inputs

### NFR-3: Maintainability

1. Modular architecture
2. Clear separation of concerns
3. Comprehensive documentation
4. Type hints throughout
5. Test coverage > 70%

### NFR-4: Security

1. API keys stored in environment variables
2. Sensitive data not logged
3. No API keys in git
4. Validate external inputs

### NFR-5: Usability

1. Clear error messages
2. Progress indicators
3. Readable reports
4. Example configurations provided

## Data Flow

### Typical Analysis Flow

1. **Input**: User provides ticker list
2. **Configuration**: System loads config and environment
3. **Parameter Analysis** (for each ticker):
   a. Collect data from relevant sources
   b. Analyze with LLM or keywords
   c. Extract flag and evidence
   d. Store results
4. **Report Generation**:
   a. Aggregate all parameter results
   b. Generate remarks
   c. Write CSV and HTML reports
   d. Save evidence JSON
5. **Output**: Reports saved to configured location

## API Requirements

### OpenRouter API

- **Endpoint**: `https://openrouter.ai/api/v1/chat/completions`
- **Authentication**: Bearer token
- **Model**: configurable (default: openai/gpt-4o)
- **Retry**: 3 attempts with exponential backoff
- **Timeout**: 30 seconds

### Telegram API

- **Library**: Telethon
- **Authentication**: API ID, API Hash, Phone
- **Session**: Persistent session file
- **Rate Limiting**: Respect Telegram limits

## Storage Requirements

### Data Directories

1. `data/research/technofunda/`: User-supplied PDFs (not in git)
2. `data/cache/`: Cached API responses
3. `data/reports/`: Generated CSV and HTML reports
4. `data/evidence/`: JSON evidence per ticker per run
5. `logs/`: Application logs

### File Naming

- Reports: `report_YYYYMMDD_HHMMSS.{csv,html}`
- Evidence: `{TICKER}_YYYYMMDD_HHMMSS.json`
- Logs: `satellite-analyser_YYYY-MM-DD.log`

## Future Enhancements (Phase 2)

1. **Backtesting Framework**: Historical signal accuracy
2. **Streamlit Dashboard**: Interactive UI
3. **Weekly Breakout Detector**: Technical analysis
4. **Automated Polling**: Scheduled runs with alerts
5. **Additional Data Sources**: Twitter, Reddit, direct APIs
6. **Portfolio Management**: Multi-portfolio tracking

## Testing Requirements

### Unit Tests

1. Test each collector independently
2. Test each parameter analyser
3. Test LLM client and fallbacks
4. Test report generation
5. Mock external dependencies

### Integration Tests

1. End-to-end pipeline test
2. Test with sample cached data
3. Verify report formats
4. Test error scenarios

### Test Data

1. Sample news items
2. Sample Telegram messages
3. Sample PDF documents
4. Mock LLM responses
5. Example configurations

## Acceptance Criteria

The system is considered complete when:

1. ✅ All 10 parameters are implemented
2. ✅ All data collectors are working (or documented as skeleton)
3. ✅ LLM integration with fallback is functional
4. ✅ CSV and HTML reports are generated correctly
5. ✅ CLI accepts ticker list and runs analysis
6. ✅ Tests pass with > 70% coverage
7. ✅ Documentation is complete
8. ✅ Example configurations provided
9. ✅ Setup scripts work on clean system

## Known Limitations

1. **Earnings Collector**: Skeleton only, needs data source
2. **Promoter Collector**: Skeleton only, needs data source
3. **News Quality**: Limited to free sources (Google News RSS)
4. **Language Support**: English only
5. **Market**: Primarily Indian stock market focused
6. **Real-time Data**: Not supported, manual execution only
7. **LLM Costs**: User responsible for OpenRouter API costs

## Glossary

- **Flag**: A discrete signal (-1, 0, +1) indicating sentiment
- **Evidence**: Supporting data with source citations
- **RAG**: Retrieval-Augmented Generation for PDF querying
- **Skeleton**: Placeholder implementation, data source TBD
- **Ticker**: Stock symbol (e.g., RELIANCE, TCS)
- **Parameter**: One of the 10 analysis dimensions

