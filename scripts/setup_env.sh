#!/bin/bash

# Setup environment for satellite-analyser

set -e

echo "=== Satellite Analyser Environment Setup ==="
echo ""

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Error: Python $REQUIRED_VERSION or higher is required"
    echo "Current version: $PYTHON_VERSION"
    exit 1
fi
echo "✓ Python $PYTHON_VERSION found"
echo ""

# Check if Poetry is installed
echo "Checking for Poetry..."
if command -v poetry &> /dev/null; then
    echo "✓ Poetry found"
    USE_POETRY=true
else
    echo "⚠ Poetry not found, will use pip"
    USE_POETRY=false
fi
echo ""

# Create virtual environment or install with Poetry
if [ "$USE_POETRY" = true ]; then
    echo "Installing dependencies with Poetry..."
    poetry install
    echo "✓ Dependencies installed"
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    echo "Upgrading pip..."
    pip install --upgrade pip
    
    echo "Installing dependencies..."
    # Convert pyproject.toml to requirements.txt manually if needed
    # For now, list core dependencies
    pip install pandas pydantic pydantic-settings requests httpx python-dotenv typer loguru pyyaml
    pip install newspaper3k beautifulsoup4 feedparser lxml yfinance
    pip install telethon PyMuPDF sentence-transformers chromadb openai
    pip install pytest pytest-asyncio black flake8 mypy
    
    echo "✓ Dependencies installed"
fi
echo ""

# Create configuration files
echo "Setting up configuration files..."
if [ ! -f config.yaml ]; then
    cp config.yaml.example config.yaml
    echo "✓ Created config.yaml from example"
else
    echo "⚠ config.yaml already exists, skipping"
fi

if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env from example"
    echo "⚠ IMPORTANT: Edit .env and add your API keys!"
else
    echo "⚠ .env already exists, skipping"
fi
echo ""

# Create data directories
echo "Creating data directories..."
mkdir -p data/research/technofunda
mkdir -p data/cache
mkdir -p data/reports
mkdir -p data/evidence
mkdir -p logs
echo "✓ Data directories created"
echo ""

# Create .gitkeep files
touch data/research/technofunda/.gitkeep
touch data/cache/.gitkeep
touch data/reports/.gitkeep
touch data/evidence/.gitkeep
echo "✓ .gitkeep files created"
echo ""

echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your API keys (OPENROUTER_API_KEY, etc.)"
echo "2. Edit config.yaml to customize settings (optional)"
echo "3. Place TechnoFunda PDF reports in data/research/technofunda/"
echo ""

if [ "$USE_POETRY" = true ]; then
    echo "To activate the environment:"
    echo "  poetry shell"
    echo ""
    echo "To run the analyser:"
    echo "  python -m core.runner --tickers \"RELIANCE,TCS\" --config config.yaml"
else
    echo "To activate the environment:"
    echo "  source venv/bin/activate"
    echo ""
    echo "To run the analyser:"
    echo "  python -m core.runner --tickers \"RELIANCE,TCS\" --config config.yaml"
fi
echo ""
echo "For more information, see README.md"

