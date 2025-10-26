"""REST API routes."""

import base64
import io
import asyncio
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import List
import pandas as pd
from loguru import logger

from backend.models.api_models import (
    ParameterInfo,
    AnalyzeRequest,
    JobStatus,
    JobResults,
)
from backend.utils.parameter_registry import AVAILABLE_PARAMETERS
from backend.services.job_manager import job_manager
from backend.services.analysis_service import run_bulk_analysis
from core.report_writer import write_csv_report, write_html_report
from core.types import TickerReport, ParameterResult, Evidence

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "satellite-analyser-api"}


@router.get("/parameters", response_model=List[ParameterInfo])
async def get_parameters():
    """Get list of all available parameters."""
    return [ParameterInfo(**param) for param in AVAILABLE_PARAMETERS]


@router.post("/analyze")
async def start_bulk_analysis(request: AnalyzeRequest, background_tasks: BackgroundTasks):
    """
    Start bulk analysis job for CSV upload.
    
    Returns job_id for polling status.
    """
    try:
        # Decode CSV data
        csv_bytes = base64.b64decode(request.csv_data)
        df = pd.read_csv(io.BytesIO(csv_bytes))
        
        # Validate CSV has ticker column
        if 'ticker' not in df.columns:
            raise HTTPException(status_code=400, detail="CSV must have 'ticker' column")
        
        tickers = df['ticker'].tolist()
        
        if not tickers:
            raise HTTPException(status_code=400, detail="No tickers found in CSV")
        
        if not request.selected_parameters:
            raise HTTPException(status_code=400, detail="At least one parameter must be selected")
        
        # Create job
        job_id = job_manager.create_job(total_tickers=len(tickers))
        
        # Start analysis in background
        background_tasks.add_task(
            run_bulk_analysis,
            tickers=tickers,
            selected_parameters=request.selected_parameters,
            job_id=job_id
        )
        
        logger.info(f"Started bulk analysis job {job_id} for {len(tickers)} tickers")
        
        return {"job_id": job_id, "total_tickers": len(tickers)}
        
    except Exception as e:
        logger.error(f"Error starting bulk analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get status of a job."""
    status = job_manager.get_status(job_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JobStatus(**status)


@router.get("/jobs/{job_id}/results", response_model=JobResults)
async def get_job_results(job_id: str):
    """Get results of a completed job."""
    results = job_manager.get_results(job_id)
    
    if results is None:
        status = job_manager.get_status(job_id)
        if not status:
            raise HTTPException(status_code=404, detail="Job not found")
        if status["status"] != "completed":
            raise HTTPException(status_code=400, detail="Job not completed yet")
    
    return JobResults(job_id=job_id, results=results)


@router.get("/jobs/{job_id}/download/{format}")
async def download_report(job_id: str, format: str):
    """
    Download job results as CSV or HTML.
    
    format: 'csv' or 'html'
    """
    if format not in ['csv', 'html']:
        raise HTTPException(status_code=400, detail="Format must be 'csv' or 'html'")
    
    results = job_manager.get_results(job_id)
    
    if results is None:
        raise HTTPException(status_code=404, detail="Results not found")
    
    try:
        # Convert results to TickerReport objects
        reports = []
        for result in results:
            # Convert parameter results
            parameters = {}
            for param_name, param_data in result['parameters'].items():
                evidence = [
                    Evidence(
                        source_type=e['source_type'],
                        source_id=e['source_id'],
                        snippet=e['snippet'],
                        relevance_score=e.get('relevance_score')
                    )
                    for e in param_data['evidence']
                ]
                
                parameters[param_name] = ParameterResult(
                    parameter_name=param_data['parameter_name'],
                    flag=param_data['flag'],
                    explanation=param_data['explanation'],
                    evidence=evidence,
                    confidence=param_data.get('confidence')
                )
            
            from datetime import datetime
            reports.append(TickerReport(
                ticker=result['ticker'],
                company_name=result.get('company_name'),
                date_scored=datetime.fromisoformat(result['date_scored']) if isinstance(result['date_scored'], str) else result['date_scored'],
                parameters=parameters,
                remarks=result['remarks']
            ))
        
        # Generate report
        if format == 'csv':
            output = io.BytesIO()
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp:
                from pathlib import Path
                tmp_path = Path(tmp.name)
                write_csv_report(reports, tmp_path)
                
                # Read back the file
                with open(tmp_path, 'rb') as f:
                    content = f.read()
                
                # Clean up
                tmp_path.unlink()
            
            return StreamingResponse(
                io.BytesIO(content),
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename=report_{job_id}.csv"}
            )
        
        else:  # html
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as tmp:
                from pathlib import Path
                tmp_path = Path(tmp.name)
                write_html_report(reports, tmp_path)
                
                # Read back the file
                with open(tmp_path, 'rb') as f:
                    content = f.read()
                
                # Clean up
                tmp_path.unlink()
            
            return StreamingResponse(
                io.BytesIO(content),
                media_type="text/html",
                headers={"Content-Disposition": f"attachment; filename=report_{job_id}.html"}
            )
    
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs")
async def list_jobs(limit: int = 10):
    """List recent jobs."""
    jobs = job_manager.list_jobs(limit=limit)
    return {"jobs": jobs}

