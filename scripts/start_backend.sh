#!/bin/bash

# Start FastAPI backend

echo "Starting Satellite Analyser Backend..."

cd "$(dirname "$0")/.."

# Check if venv exists
if [ -d "venv" ]; then
    source venv/bin/activate
elif command -v poetry &> /dev/null; then
    poetry shell
else
    echo "Error: No virtual environment found"
    exit 1
fi

# Start backend (run from project root to ensure proper module resolution)
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 --ws-ping-interval 30

