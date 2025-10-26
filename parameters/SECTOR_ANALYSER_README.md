# Sector Analyser - Comprehensive Documentation

## Overview

The Sector Analyser is an advanced parameter that detects sector-level headwinds or tailwinds for a given stock ticker. It uses a multi-stage pipeline to provide comprehensive analysis based on real-time news and sector trends.

## Analysis Pipeline

The sector analyser follows a 5-step comprehensive pipeline:

### 1. **Sector Identification**
- Automatically identifies the sector and industry for the given ticker
- Uses multiple data sources:
  - **yfinance** (primary, free, most reliable)
  - **Alpha Vantage API** (fallback, requires API key)
- Caches results for performance

### 2. **Comprehensive News Collection**
- Collects news at two levels:
  - **Company-specific news**: Articles about the specific ticker/company
  - **Sector-level news**: Articles about the broader sector and industry
- Configurable limits for both types of news
- Uses Google News RSS feeds with intelligent query construction

### 3. **Full Content Scraping**
- Scrapes full article content from news URLs
- Uses multiple scraping strategies:
  - **newspaper3k** (primary, optimized for news articles)
  - **BeautifulSoup** (fallback, general-purpose HTML parsing)
- Implements rate limiting and retry logic
- Caches scraped content

### 4. **Local LLM Summarization**
- Summarizes article content using local LLM models
- Supports two providers:
  - **Ollama** (default, recommended)
  - **LM Studio** (alternative)
- Benefits:
  - Cost-effective (no API costs for summarization)
  - Privacy-preserving (data stays local)
  - Fast processing for large volumes of text
- Automatic fallback to OpenRouter if local LLM unavailable

### 5. **OpenAI Analysis**
- Final analysis using OpenAI (via OpenRouter)
- Determines the sector flag: +1 (tailwinds), 0 (neutral), -1 (headwinds)
- Provides detailed explanation (max 200 chars)
- Considers:
  - Sector trends
  - Government policies
  - Regulatory changes
  - Demand patterns
  - Industry outlook

## Flag Values

- **+1 (Tailwinds)**: Sector experiencing positive trends, growth, favorable policies
- **0 (Neutral)**: No clear sector signal or mixed signals
- **-1 (Headwinds)**: Sector facing regulatory issues, declining demand, negative trends

## Configuration

### config.yaml Settings

```yaml
# Local LLM Configuration (for summarization)
local_llm:
  enabled: true
  provider: ollama  # 'ollama' or 'lmstudio'
  base_url: http://localhost:11434  # Ollama default
  model: llama3.2  # Model name
  fallback_to_openrouter: true  # Fallback if local LLM fails

# Sector Analysis Configuration
sector_analysis:
  identify_sector: true
  collect_sector_news: true
  max_company_articles: 10  # Max articles to scrape for company
  max_sector_articles: 15  # Max articles to scrape for sector
  scrape_full_content: true
  use_local_llm_for_summary: true
```

## Setup Instructions

### 1. Install Required Dependencies

All required Python packages are already in `requirements.txt`:
- `yfinance` - For sector identification
- `newspaper3k` - For article scraping
- `beautifulsoup4` - For HTML parsing
- `requests` - For HTTP requests

### 2. Set Up Local LLM (Recommended)

#### Option A: Ollama (Recommended)

1. Install Ollama: https://ollama.ai/
2. Pull a model:
   ```bash
   ollama pull llama3.2
   ```
3. Verify it's running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

#### Option B: LM Studio

1. Download LM Studio: https://lmstudio.ai/
2. Download a model (e.g., Llama 3.2, Mistral)
3. Start the local server (default port: 1234)
4. Update config.yaml:
   ```yaml
   local_llm:
     provider: lmstudio
     base_url: http://localhost:1234
     model: local-model
   ```

### 3. Optional: Alpha Vantage API Key

For enhanced sector identification (fallback):
```bash
export ALPHA_VANTAGE_API_KEY=your_key_here
```

Get a free API key: https://www.alphavantage.co/support/#api-key

## Usage Example

```python
from parameters.sector_analyser import SectorAnalyser
from core.types import Config
import yaml

# Load config
with open("config.yaml") as f:
    config_dict = yaml.safe_load(f)
    config = Config(**config_dict)

# Initialize analyser
analyser = SectorAnalyser(config)

# Run analysis
result = await analyser.analyse(ticker="AAPL", company_name="Apple Inc.")

print(f"Flag: {result.flag}")
print(f"Explanation: {result.explanation}")
print(f"Evidence count: {len(result.evidence)}")
```

## Architecture

### New Components

1. **`services/sector_identifier.py`**
   - Identifies sector/industry for tickers
   - Supports multiple data sources
   - Caches results

2. **`services/news_scraper.py`**
   - Scrapes full content from news URLs
   - Multiple scraping strategies
   - Rate limiting and retry logic

3. **`nlp/local_llm_client.py`**
   - Client for Ollama and LM Studio
   - Summarization and text generation
   - Automatic availability checking

### Enhanced Components

1. **`collectors/news_collector.py`**
   - Added `collect_with_full_content()` method
   - Added `collect_sector_news()` method
   - Integrated with NewsContentScraper

2. **`parameters/sector_analyser.py`**
   - Complete rewrite with 5-step pipeline
   - Comprehensive error handling
   - Detailed logging

## Performance Considerations

### Caching
- News articles are cached for 24 hours (configurable)
- Sector identification results are cached in memory
- Reduces API calls and improves response time

### Rate Limiting
- 0.5 second delay between article scrapes
- Prevents overwhelming news sources
- Configurable in NewsContentScraper

### Timeouts
- News scraping: 10 seconds per article
- Local LLM: 120 seconds (local models can be slower)
- OpenRouter: 30 seconds

## Error Handling

The analyser implements comprehensive error handling:

1. **Sector Identification Fails**: Returns "Unknown" sector, continues with company news only
2. **News Collection Fails**: Returns neutral flag (0) with explanation
3. **Content Scraping Fails**: Uses article snippets as fallback
4. **Local LLM Fails**: Automatically falls back to OpenRouter
5. **OpenAI Analysis Fails**: Uses keyword-based analysis as last resort

## Evidence Types

The analyser provides two types of evidence:

1. **company_news**: News articles specifically about the company/ticker
2. **sector_news**: News articles about the broader sector/industry

Each evidence item includes:
- `source_type`: Type of evidence
- `source_id`: URL of the news article
- `snippet`: Article title

## Logging

Comprehensive logging at multiple levels:
- INFO: Major pipeline steps, results
- DEBUG: Detailed scraping, API calls
- WARNING: Fallbacks, degraded functionality
- ERROR: Failures with stack traces

## Troubleshooting

### Local LLM Not Available
**Symptom**: Warning "Local LLM not available, will use OpenRouter for summarization"

**Solutions**:
1. Verify Ollama/LM Studio is running
2. Check the base_url in config.yaml
3. Test with: `curl http://localhost:11434/api/tags` (Ollama)
4. Enable fallback: `fallback_to_openrouter: true`

### No News Found
**Symptom**: Flag=0, "No news available for sector analysis"

**Solutions**:
1. Check internet connectivity
2. Verify ticker symbol is correct
3. Try with company_name parameter
4. Increase `lookback_days` in config.yaml

### Scraping Failures
**Symptom**: Many "Failed to scrape article" warnings

**Solutions**:
1. Some news sites block scrapers - this is normal
2. The analyser will use article snippets as fallback
3. Adjust `max_company_articles` to scrape fewer articles
4. Check if you need a VPN (some sites are geo-restricted)

### Slow Performance
**Symptom**: Analysis takes a long time

**Solutions**:
1. Reduce `max_company_articles` and `max_sector_articles`
2. Set `scrape_full_content: false` to skip scraping
3. Ensure local LLM is running (faster than OpenRouter)
4. Check cache is enabled: `cache_enabled: true`

## Future Enhancements

Potential improvements for future versions:

1. **Multi-source sector identification**: Add more data sources (Bloomberg, Reuters)
2. **Sentiment analysis**: Add sentiment scoring to news articles
3. **Historical trends**: Track sector trends over time
4. **Peer comparison**: Compare company performance vs sector peers
5. **Custom sector definitions**: Allow user-defined sector classifications
6. **Async scraping**: Parallel article scraping for better performance
7. **Advanced summarization**: Use RAG (Retrieval Augmented Generation) for better summaries

## API Reference

### SectorAnalyser

#### Methods

##### `__init__(config: Config)`
Initialize the sector analyser with configuration.

##### `async analyse(ticker: str, company_name: Optional[str] = None) -> ParameterResult`
Perform comprehensive sector analysis.

**Parameters:**
- `ticker`: Stock ticker symbol (e.g., "AAPL")
- `company_name`: Optional company name for better news search

**Returns:**
- `ParameterResult` with flag, explanation, evidence, and confidence

### SectorIdentifier

#### Methods

##### `identify_sector(ticker: str) -> Dict[str, Any]`
Identify sector and industry for a ticker.

**Returns:**
```python
{
    "sector": "Technology",
    "industry": "Consumer Electronics",
    "source": "yfinance"
}
```

##### `get_sector_keywords(sector: str) -> list[str]`
Get relevant keywords for a sector.

### LocalLLMClient

#### Methods

##### `__init__(provider: str = "ollama", base_url: Optional[str] = None, model: Optional[str] = None)`
Initialize local LLM client.

##### `is_available() -> bool`
Check if the local LLM service is available.

##### `summarize_text(text: str, max_length: int = 500) -> Optional[str]`
Summarize text using the local LLM.

##### `summarize_multiple_articles(articles: Dict[str, str], max_summary_length: int = 300) -> str`
Summarize multiple articles into a single comprehensive summary.

### NewsContentScraper

#### Methods

##### `scrape_article(url: str) -> Optional[str]`
Scrape full content from a news article URL.

##### `scrape_multiple(urls: list[str], max_articles: int = 10) -> dict[str, str]`
Scrape multiple articles with rate limiting.

## License

Part of the satellite-analyser project.


