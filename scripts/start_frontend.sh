#!/bin/bash

# Start React frontend

echo "Starting Satellite Analyser Frontend..."

cd "$(dirname "$0")/../frontend"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Start frontend
npm start

