#!/bin/bash

# Start both backend and frontend in development mode

echo "Starting Satellite Analyser in development mode..."
echo ""

cd "$(dirname "$0")"

# Start backend in background
echo "Starting backend server..."
./start_backend.sh &
BACKEND_PID=$!

# Wait a bit for backend to start
echo "Waiting for backend to initialize..."
sleep 3

# Start frontend in current terminal
echo "Starting frontend in current terminal..."
echo ""
echo "=== Development servers started ==="
echo "Backend: http://localhost:8000 (running in background)"
echo "Frontend: http://localhost:3000 (in this terminal)"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Backend PID: $BACKEND_PID"
echo "To view backend logs: tail -f ../logs/backend_*.log"
echo ""
echo "Press Ctrl+C to stop frontend (backend will continue)"
echo "To stop backend: kill $BACKEND_PID"
echo ""

# Trap to clean up backend on exit
trap "echo 'Stopping backend...'; kill $BACKEND_PID 2>/dev/null; exit" INT TERM

./start_frontend.sh

# If frontend exits, ask about backend
echo ""
echo "Frontend stopped. Backend is still running (PID: $BACKEND_PID)"
read -p "Stop backend too? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    kill $BACKEND_PID 2>/dev/null
    echo "Backend stopped."
fi

