/**
 * REST API client for Satellite Analyser backend
 */

import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const api = {
  /**
   * Get list of available parameters
   */
  getParameters: () => axios.get(`${API_BASE}/api/parameters`),

  /**
   * Start bulk analysis job (CSV upload)
   */
  startBulkAnalysis: (data) => axios.post(`${API_BASE}/api/analyze`, data),

  /**
   * Get job status
   */
  getJobStatus: (jobId) => axios.get(`${API_BASE}/api/jobs/${jobId}`),

  /**
   * Get job results
   */
  getResults: (jobId) => axios.get(`${API_BASE}/api/jobs/${jobId}/results`),

  /**
   * Download report as CSV or HTML
   */
  downloadReport: (jobId, format) =>
    axios.get(`${API_BASE}/api/jobs/${jobId}/download/${format}`, {
      responseType: 'blob'
    }),

  /**
   * List recent jobs
   */
  listJobs: (limit = 10) => axios.get(`${API_BASE}/api/jobs?limit=${limit}`)
};

