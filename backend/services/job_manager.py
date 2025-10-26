"""Job manager for bulk analysis."""

import uuid
import asyncio
from datetime import datetime
from typing import Dict, Optional, List
from threading import Lock


class JobManager:
    """Manages bulk analysis jobs."""

    def __init__(self):
        """Initialize job manager."""
        self.jobs: Dict[str, Dict] = {}
        self.lock = Lock()

    def create_job(self, total_tickers: int) -> str:
        """Create a new job and return job_id."""
        job_id = f"default_{int(datetime.now().timestamp())}_{uuid.uuid4().hex[:8]}"

        with self.lock:
            self.jobs[job_id] = {
                "job_id": job_id,
                "status": "queued",
                "progress": 0,
                "current_ticker": None,
                "total_tickers": total_tickers,
                "completed_tickers": 0,
                "created_at": datetime.now().isoformat(),
                "completed_at": None,
                "error": None,
                "results": [],
            }

        return job_id

    def update_status(
        self,
        job_id: str,
        status: Optional[str] = None,
        current_ticker: Optional[str] = None,
        completed_tickers: Optional[int] = None,
        error: Optional[str] = None,
    ):
        """Update job status."""
        with self.lock:
            if job_id not in self.jobs:
                return

            job = self.jobs[job_id]

            if status:
                job["status"] = status
                if status == "completed" or status == "failed":
                    job["completed_at"] = datetime.now().isoformat()

            if current_ticker is not None:
                job["current_ticker"] = current_ticker

            if completed_tickers is not None:
                job["completed_tickers"] = completed_tickers
                if job["total_tickers"] > 0:
                    job["progress"] = int((completed_tickers / job["total_tickers"]) * 100)

            if error:
                job["error"] = error

    def add_result(self, job_id: str, result: Dict):
        """Add a result to the job."""
        with self.lock:
            if job_id in self.jobs:
                self.jobs[job_id]["results"].append(result)

    def get_status(self, job_id: str) -> Optional[Dict]:
        """Get job status."""
        with self.lock:
            return self.jobs.get(job_id)

    def get_results(self, job_id: str) -> Optional[List[Dict]]:
        """Get job results."""
        with self.lock:
            job = self.jobs.get(job_id)
            if job and job["status"] == "completed":
                return job["results"]
            return None

    def list_jobs(self, limit: int = 10) -> List[Dict]:
        """List recent jobs."""
        with self.lock:
            jobs_list = sorted(
                self.jobs.values(), key=lambda x: x["created_at"], reverse=True
            )
            return jobs_list[:limit]


# Global job manager instance
job_manager = JobManager()

