/**
 * Results page for bulk CSV analysis with polling
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  Typography,
  Box,
  LinearProgress,
  Button,
  Alert,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import DownloadIcon from '@mui/icons-material/Download';
import { api } from '../services/api';

export default function ResultsPage() {
  const { jobId } = useParams();
  const navigate = useNavigate();
  
  const [jobStatus, setJobStatus] = useState(null);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadJobStatus();
    const interval = setInterval(loadJobStatus, 3000);
    return () => clearInterval(interval);
  }, [jobId]);

  useEffect(() => {
    if (jobStatus?.status === 'completed') {
      loadResults();
    }
  }, [jobStatus?.status]);

  const loadJobStatus = async () => {
    try {
      const response = await api.getJobStatus(jobId);
      setJobStatus(response.data);
    } catch (err) {
      setError('Failed to load job status');
    }
  };

  const loadResults = async () => {
    try {
      const response = await api.getResults(jobId);
      setResults(response.data.results);
    } catch (err) {
      console.error('Failed to load results:', err);
    }
  };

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
        </Box>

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
                  </TableRow>
                </TableHead>
                <TableBody>
                  {results.map((result) => (
                    <TableRow key={result.ticker} hover>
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
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </>
        )}

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}
      </Paper>
    </Container>
  );
}

