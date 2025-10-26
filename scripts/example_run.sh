#!/bin/bash

# Example run script with sample tickers

set -e

echo "=== Satellite Analyser Example Run ==="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found"
    echo "Please run scripts/setup_env.sh first"
    exit 1
fi

# Check if config.yaml exists
if [ ! -f config.yaml ]; then
    echo "Error: config.yaml not found"
    echo "Please run scripts/setup_env.sh first"
    exit 1
fi

# Sample tickers (Indian stocks)
TICKERS="RELIANCE,TCS,INFY,HDFCBANK,ICICIBANK"

echo "Running analysis for tickers: $TICKERS"
echo ""

# Check if we should use poetry or venv
if command -v poetry &> /dev/null && [ -f pyproject.toml ]; then
    echo "Using Poetry environment..."
    poetry run python -m core.runner --tickers "$TICKERS" --config config.yaml
else
    # Check if venv is activated
    if [ -z "$VIRTUAL_ENV" ]; then
        echo "Activating virtual environment..."
        if [ -d venv ]; then
            source venv/bin/activate
        else
            echo "Error: Virtual environment not found"
            echo "Please run scripts/setup_env.sh first"
            exit 1
        fi
    fi
    
    echo "Running analysis..."
    python -m core.runner --tickers "$TICKERS" --config config.yaml
fi

echo ""
echo "=== Analysis Complete ==="
echo ""
echo "Reports generated in data/reports/"
echo "Evidence saved in data/evidence/"
echo ""

# Show the latest report
LATEST_HTML=$(ls -t data/reports/*.html 2>/dev/null | head -n1)
LATEST_CSV=$(ls -t data/reports/*.csv 2>/dev/null | head -n1)

if [ -n "$LATEST_HTML" ]; then
    echo "Latest HTML report: $LATEST_HTML"
    
    # Try to open HTML report in browser
    if command -v open &> /dev/null; then
        echo "Opening report in browser..."
        open "$LATEST_HTML"
    elif command -v xdg-open &> /dev/null; then
        echo "Opening report in browser..."
        xdg-open "$LATEST_HTML"
    fi
fi

if [ -n "$LATEST_CSV" ]; then
    echo "Latest CSV report: $LATEST_CSV"
fi

echo ""
echo "For dry-run mode (no files saved), use:"
echo "  python -m core.runner --tickers \"$TICKERS\" --dry-run"

