"""WebSocket endpoint for real-time single ticker analysis."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
from loguru import logger

from backend.services.analysis_service import run_single_ticker_analysis

router = APIRouter()


class WebSocketManager:
    """Manages WebSocket connections."""

    def __init__(self):
        """Initialize WebSocket manager."""
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept and store WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info("WebSocket connection established")

    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info("WebSocket connection closed")

    async def send_message(self, websocket: WebSocket, message: dict):
        """Send JSON message to WebSocket."""
        await websocket.send_json(message)


# Global WebSocket manager
manager = WebSocketManager()


@router.websocket("/ws/analyze-single")
async def websocket_analyze_single(websocket: WebSocket):
    """
    WebSocket endpoint for real-time single ticker analysis.
    
    Client sends: {ticker: str, selected_parameters: List[str]}
    Server streams back parameter updates in real-time.
    """
    await manager.connect(websocket)
    
    try:
        # Receive analysis request
        data = await websocket.receive_json()
        ticker = data.get('ticker')
        selected_params = data.get('selected_parameters', [])
        
        if not ticker:
            await manager.send_message(websocket, {
                "type": "error",
                "data": {"message": "Ticker is required"}
            })
            return
        
        if not selected_params:
            await manager.send_message(websocket, {
                "type": "error",
                "data": {"message": "At least one parameter must be selected"}
            })
            return
        
        logger.info(f"Starting WebSocket analysis for {ticker} with {len(selected_params)} parameters")
        
        # Run analysis with WebSocket updates
        await run_single_ticker_analysis(
            ticker=ticker,
            selected_parameters=selected_params,
            websocket=websocket
        )
        
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await manager.send_message(websocket, {
                "type": "error",
                "data": {"message": str(e)}
            })
        except:
            pass
        manager.disconnect(websocket)

