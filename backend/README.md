# Satellite Analyser Backend API

FastAPI backend for the Satellite Analyser stock analysis system.

## Features

- REST API for bulk CSV analysis
- WebSocket endpoint for real-time single ticker analysis
- Job management with polling support
- CSV and HTML report downloads

## Installation

```bash
# From project root
pip install -r requirements.txt
```

## Running the Server

```bash
# From project root
bash scripts/start_backend.sh

# Or manually
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## REST API Endpoints

### Health Check
```
GET /api/health
```

### Get Available Parameters
```
GET /api/parameters
Response: [{"id": "sector_analysis", "name": "Sector Analysis", "description": "..."}]
```

### Start Bulk Analysis
```
POST /api/analyze
Body: {
  "csv_data": "base64_encoded_csv",
  "selected_parameters": ["sector_analysis", "orderbook_changes"]
}
Response: {"job_id": "...", "total_tickers": 10}
```

### Get Job Status
```
GET /api/jobs/{job_id}
Response: {
  "job_id": "...",
  "status": "running",
  "progress": 50,
  "current_ticker": "RELIANCE",
  "total_tickers": 10,
  "completed_tickers": 5
}
```

### Get Job Results
```
GET /api/jobs/{job_id}/results
Response: {"job_id": "...", "results": [...]}
```

### Download Report
```
GET /api/jobs/{job_id}/download/{format}
format: 'csv' or 'html'
```

### List Recent Jobs
```
GET /api/jobs?limit=10
```

## WebSocket Endpoint

### Real-time Single Ticker Analysis
```
WS /ws/analyze-single
```

**Client sends:**
```json
{
  "ticker": "RELIANCE",
  "selected_parameters": ["sector_analysis", "orderbook_changes"]
}
```

**Server streams back:**

1. **Started**
```json
{
  "type": "started",
  "ticker": "RELIANCE",
  "total_parameters": 2
}
```

2. **Parameter Progress**
```json
{
  "type": "parameter_progress",
  "data": {
    "parameter": "sector_analysis",
    "progress": 50
  }
}
```

3. **Parameter Complete**
```json
{
  "type": "parameter_complete",
  "data": {
    "parameter": "sector_analysis",
    "result": {
      "flag": 1,
      "explanation": "...",
      "evidence": [...]
    }
  }
}
```

4. **Completed**
```json
{
  "type": "completed",
  "data": {
    "ticker": "RELIANCE",
    "results": {...}
  }
}
```

5. **Error**
```json
{
  "type": "error",
  "data": {"message": "Error description"}
}
```

## Configuration

Edit `backend/config.py` or set environment variables:

```bash
# API Settings
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=["http://localhost:3000"]

# WebSocket Settings
WS_HEARTBEAT_INTERVAL=30
WS_TIMEOUT=3600

# Job Settings
MAX_CONCURRENT_JOBS=3
JOB_TIMEOUT=7200
```

## Architecture

- `main.py` - FastAPI application entry point
- `config.py` - Configuration management
- `api/routes.py` - REST API endpoints
- `api/websocket.py` - WebSocket endpoint
- `models/api_models.py` - Pydantic request/response models
- `services/job_manager.py` - Job orchestration for bulk analysis
- `services/analysis_service.py` - Integration with core analysis engine
- `utils/parameter_registry.py` - Parameter metadata

## Development

```bash
# Run with auto-reload
uvicorn main:app --reload

# Run tests
pytest tests/test_api/
```

## Notes

- Jobs are stored in-memory (will reset on server restart)
- WebSocket connections automatically close after completion
- For production, consider using Redis for job storage

