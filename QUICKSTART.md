# Quick Start Guide

Get up and running with Satellite Analyser in 5 minutes!

## Prerequisites

- Python 3.11 or higher
- Internet connection
- OpenRouter API key ([Get one here](https://openrouter.ai/))

## Installation (3 steps)

### Step 1: Setup Environment

```bash
# Run the automated setup script
bash scripts/setup_env.sh
```

This will:
- Create virtual environment
- Install all dependencies
- Create config files
- Create data directories

### Step 2: Configure API Keys

Edit the `.env` file:

```bash
# Required - Get from https://openrouter.ai/
OPENROUTER_API_KEY=your_actual_key_here

# Optional - Only if you want Telegram analysis
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_PHONE=your_phone
```

### Step 3: Run Your First Analysis

```bash
# Activate environment (if using venv)
source venv/bin/activate

# Or with Poetry
poetry shell

# Run analysis on sample tickers
python -m core.runner --tickers "RELIANCE,TCS,INFY"
```

That's it! 🎉

## View Results

Reports are generated in `data/reports/`:
- `report_YYYYMMDD_HHMMSS.html` - Open this in your browser
- `report_YYYYMMDD_HHMMSS.csv` - Open in Excel/Sheets

## Example Usage

### Analyze Single Ticker
```bash
python -m core.runner --tickers "RELIANCE"
```

### Analyze Multiple Tickers
```bash
python -m core.runner --tickers "RELIANCE,TCS,INFY,HDFCBANK"
```

### Analyze from CSV File
Create `tickers.csv`:
```csv
ticker,company_name
RELIANCE,Reliance Industries
TCS,Tata Consultancy Services
INFY,Infosys
```

Run:
```bash
python -m core.runner --tickers tickers.csv
```

### Dry Run (No Files Saved)
```bash
python -m core.runner --tickers "RELIANCE" --dry-run
```

## Adding TechnoFunda Reports

1. Place your PDF research reports in `data/research/technofunda/`
2. Run analysis - PDFs will be automatically indexed
3. The system will extract ratings and recommendations

## Customization

Edit `config.yaml` to customize:
- News lookback period (default: 30 days)
- Telegram channels to monitor
- Number of articles to fetch
- Report output preferences

## Troubleshooting

### "Config file not found"
```bash
cp config.yaml.example config.yaml
```

### "OpenRouter API key not configured"
Make sure `.env` file has `OPENROUTER_API_KEY=your_key`

### No news collected
- Check internet connection
- Try again (might be rate limited)
- Check logs in `logs/` directory

### Telegram not working
- Telegram integration is optional
- Set credentials in `.env` if you want it
- System works fine without Telegram

## What Gets Analyzed?

For each ticker, the system analyzes:

1. ✅ **Sector Trends** - Industry headwinds/tailwinds
2. ✅ **New Orders** - Contract wins, orderbook changes
3. ✅ **Recent Results** - Latest quarterly earnings
4. ✅ **Upcoming Results** - Results expected soon?
5. ✅ **Social Sentiment** - Telegram channel discussions
6. ✅ **Research Reports** - TechnoFunda PDF analysis
7. ✅ **Promoter Holdings** - Shareholding changes
8. ✅ **Governance** - Any red flags?
9. ✅ **Expansion** - New markets/geographies
10. ✅ **Product Launches** - New offerings

Each parameter returns:
- **Flag**: -1 (negative), 0 (neutral), +1 (positive)
- **Explanation**: Brief reasoning
- **Evidence**: Source links/citations

## Understanding the Report

### HTML Report
- **Green cells (+1)**: Positive signal
- **Yellow cells (0)**: Neutral/no signal
- **Red cells (-1)**: Negative signal
- Click on rows to see detailed evidence

### CSV Report
- Import into Excel/Sheets for further analysis
- Each parameter has a flag and explanation column
- Filter/sort by flags to find opportunities

## Next Steps

1. ✅ Run your first analysis
2. 📊 Review the HTML report
3. 📑 Add your own PDF reports
4. ⚙️ Customize config.yaml
5. 📈 Analyze more tickers!

## Run Tests (Optional)

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Open coverage report
open htmlcov/index.html
```

## Example Script

Use the provided example:
```bash
bash scripts/example_run.sh
```

This will:
- Analyze 5 sample tickers
- Generate reports
- Automatically open HTML in browser

## Getting Help

- Check `README.md` for detailed documentation
- Check `FUNCTIONAL_REQUIREMENTS.md` for specifications
- Check `PROJECT_SUMMARY.md` for implementation details
- Open an issue on GitHub for bugs/questions

## Important Notes

⚠️ **This is analysis tool, not investment advice**
- Do your own research
- Verify all information
- Past performance doesn't guarantee future results

⚠️ **API Costs**
- OpenRouter charges per token
- News/Telegram data is cached (24 hours)
- Typical cost: $0.01-0.05 per ticker

⚠️ **Data Sources**
- News: Free (Google News RSS)
- Telegram: Free (requires API keys)
- PDFs: Your own research reports
- Earnings/Promoter data: Not yet implemented (skeleton only)

---

**Ready to analyze?** Run: `python -m core.runner --tickers "RELIANCE"`

Happy Analyzing! 🚀

