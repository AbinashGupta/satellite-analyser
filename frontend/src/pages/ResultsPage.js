/**
 * Results page for bulk CSV analysis with polling
 */

import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import DownloadIcon from '@mui/icons-material/Download';
import {
  Alert,
  Box,
  Button,
  Chip,
  Container,
  LinearProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography
} from '@mui/material';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api';

export default function ResultsPage() {
  const { jobId } = useParams();
  const navigate = useNavigate();

  const [jobStatus, setJobStatus] = useState(null);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [loadingResults, setLoadingResults] = useState(false);
  const [resultsError, setResultsError] = useState(null);
  const loadingResultsRef = useRef(false);

  useEffect(() => {
    loadJobStatus();
    const interval = setInterval(loadJobStatus, 3000);
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [jobId]);

  useEffect(() => {
    if (jobStatus?.status === 'completed' && !loadingResultsRef.current) {
      loadResults();
    }
  }, [jobStatus?.status, loadResults]);

  const loadJobStatus = async () => {
    try {
      const response = await api.getJobStatus(jobId);
      setJobStatus(response.data);
      setError(null);
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to load job status';
      setError(`Failed to load job status: ${errorMessage}`);
      console.error('Error loading job status:', err);
    }
  };

  const loadResults = useCallback(async () => {
    if (loadingResultsRef.current) return; // Prevent multiple simultaneous requests

    loadingResultsRef.current = true;
    setLoadingResults(true);
    setResultsError(null);

    try {
      const response = await api.getResults(jobId);
      const resultsData = response.data?.results || response.data;

      if (!resultsData || (Array.isArray(resultsData) && resultsData.length === 0)) {
        setResultsError('No results found. The analysis may have completed without generating any results.');
        setResults([]);
      } else {
        setResults(Array.isArray(resultsData) ? resultsData : [resultsData]);
        setResultsError(null);
      }
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to load results';
      setResultsError(`Failed to load results: ${errorMessage}`);
      console.error('Error loading results:', err);
      setResults(null);
    } finally {
      setLoadingResults(false);
      loadingResultsRef.current = false;
    }
  }, [jobId]);

  const handleDownload = async (format) => {
    try {
      const response = await api.downloadReport(jobId, format);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${jobId}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (err) {
      setError(`Failed to download ${format} report`);
    }
  };

  const getFlagColor = (flag) => {
    if (flag > 0) return 'success';
    if (flag < 0) return 'error';
    return 'default';
  };

  const getFlagLabel = (flag) => {
    if (flag > 0) return `+${flag}`;
    return `${flag}`;
  };

  const calculateTotalScore = (result) => {
    if (!result.parameters) return 0;
    return Object.values(result.parameters).reduce((sum, param) => sum + (param.flag || 0), 0);
  };

  const getTotalScoreColor = (score) => {
    if (score > 0) return 'success';
    if (score < 0) return 'error';
    return 'default';
  };

  const handleRowClick = (ticker) => {
    navigate(`/results/${jobId}/ticker/${ticker}`);
  };

  if (!jobStatus) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Typography>Loading...</Typography>
      </Container>
    );
  }

  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate('/')}
        sx={{ mb: 2 }}
      >
        Back to Home
      </Button>

      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" gutterBottom>
          Bulk Analysis Results
        </Typography>

        <Box sx={{ mb: 3 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="body2">
              Status: <strong>{jobStatus.status.toUpperCase()}</strong>
            </Typography>
            <Typography variant="body2">
              {jobStatus.completed_tickers} / {jobStatus.total_tickers} completed
            </Typography>
          </Box>

          {jobStatus.status === 'running' && (
            <>
              <LinearProgress
                variant="determinate"
                value={jobStatus.progress}
                sx={{ mb: 1 }}
              />
              <Typography variant="caption" color="text.secondary">
                Currently analyzing: {jobStatus.current_ticker || 'Initializing...'}
              </Typography>
            </>
          )}

          {jobStatus.status === 'failed' && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {jobStatus.error || 'Analysis failed'}
            </Alert>
          )}

          {jobStatus.status === 'completed' && loadingResults && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="body2" color="text.secondary">
                Loading results...
              </Typography>
              <LinearProgress sx={{ mt: 1 }} />
            </Box>
          )}

          {jobStatus.status === 'completed' && !loadingResults && resultsError && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {resultsError}
            </Alert>
          )}

          {jobStatus.status === 'completed' && !loadingResults && results && results.length === 0 && (
            <Alert severity="warning" sx={{ mt: 2 }}>
              Analysis completed but no results are available. This may indicate that all tickers failed to analyze.
            </Alert>
          )}
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }}>
            {error}
          </Alert>
        )}

        {resultsError && !loadingResults && (
          <Alert severity="error" sx={{ mb: 3 }}>
            {resultsError}
          </Alert>
        )}

        {results && results.length > 0 && (
          <>
            <Box sx={{ mb: 3, display: 'flex', gap: 2 }}>
              <Button
                variant="contained"
                startIcon={<DownloadIcon />}
                onClick={() => handleDownload('csv')}
              >
                Download CSV
              </Button>
              <Button
                variant="outlined"
                startIcon={<DownloadIcon />}
                onClick={() => handleDownload('html')}
              >
                Download HTML
              </Button>
            </Box>

            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell><strong>Ticker</strong></TableCell>
                    {Object.keys(results[0].parameters).map(paramName => (
                      <TableCell key={paramName} align="center">
                        <strong>{paramName.replace(/_/g, ' ').toUpperCase()}</strong>
                      </TableCell>
                    ))}
                    <TableCell align="center"><strong>TOTAL SCORE</strong></TableCell>
                    <TableCell align="center"><strong>STATUS</strong></TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {results.map((result) => {
                    const totalScore = calculateTotalScore(result);
                    return (
                      <TableRow
                        key={result.ticker}
                        hover
                        onClick={() => handleRowClick(result.ticker)}
                        sx={{ cursor: 'pointer' }}
                      >
                        <TableCell>
                          <strong>{result.ticker}</strong>
                        </TableCell>
                        {Object.entries(result.parameters).map(([paramName, paramData]) => (
                          <TableCell key={paramName} align="center">
                            <Chip
                              label={getFlagLabel(paramData.flag)}
                              color={getFlagColor(paramData.flag)}
                              size="small"
                              title={paramData.explanation}
                            />
                          </TableCell>
                        ))}
                        <TableCell align="center">
                          <Chip
                            label={totalScore > 0 ? `+${totalScore}` : `${totalScore}`}
                            color={getTotalScoreColor(totalScore)}
                            size="medium"
                            sx={{ fontWeight: 'bold' }}
                          />
                        </TableCell>
                        <TableCell align="center">
                          {result.ai_error && (
                            <Chip
                              label="AI_ERROR"
                              color="warning"
                              size="small"
                              title="AI analysis failed, fallback values used"
                            />
                          )}
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          </>
        )}

        {jobStatus.status === 'completed' && !loadingResults && !results && !resultsError && (
          <Alert severity="info" sx={{ mt: 2 }}>
            Results are being loaded...
          </Alert>
        )}
      </Paper>
    </Container>
  );
}

