/**
 * Ticker detail page showing full analysis results for a single ticker
 */

import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  Typography,
  Box,
  Button,
  Alert,
  Chip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Divider,
  CircularProgress
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import CodeIcon from '@mui/icons-material/Code';
import { api } from '../services/api';

export default function TickerDetailPage() {
  const { jobId, ticker } = useParams();
  const navigate = useNavigate();
  
  const [results, setResults] = useState(null);
  const [tickerData, setTickerData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [jsonExpanded, setJsonExpanded] = useState(false);

  useEffect(() => {
    loadResults();
  }, [jobId]);

  useEffect(() => {
    if (results && ticker) {
      const found = results.find(r => r.ticker === ticker);
      setTickerData(found || null);
      setLoading(false);
      if (!found) {
        setError(`Ticker ${ticker} not found in results`);
      }
    }
  }, [results, ticker]);

  const loadResults = async () => {
    try {
      const response = await api.getResults(jobId);
      setResults(response.data.results);
    } catch (err) {
      setError('Failed to load results');
      setLoading(false);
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

  const formatJSON = (obj) => {
    return JSON.stringify(obj, null, 2);
  };

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ py: 4, display: 'flex', justifyContent: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error || !tickerData) {
    return (
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => navigate(`/results/${jobId}`)}
          sx={{ mb: 2 }}
        >
          Back to Results
        </Button>
        <Alert severity="error">{error || `Ticker ${ticker} not found`}</Alert>
      </Container>
    );
  }

  const overallSummary = tickerData.full_ai_response?.overall_summary || tickerData.remarks;
  const hasFullAIResponse = !!tickerData.full_ai_response;

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate(`/results/${jobId}`)}
        sx={{ mb: 2 }}
      >
        Back to Results
      </Button>

      <Paper sx={{ p: 3 }}>
        <Box sx={{ mb: 3 }}>
          <Typography variant="h4" gutterBottom>
            {tickerData.ticker} - Analysis Details
          </Typography>
          {tickerData.company_name && (
            <Typography variant="subtitle1" color="text.secondary">
              {tickerData.company_name}
            </Typography>
          )}
        </Box>

        {tickerData.ai_error && (
          <Alert severity="warning" sx={{ mb: 3 }}>
            AI analysis encountered an error. Fallback values were used for this ticker.
          </Alert>
        )}

        {/* Overall Summary */}
        {overallSummary && (
          <Box sx={{ mb: 4 }}>
            <Typography variant="h6" gutterBottom>
              Overall Summary
            </Typography>
            <Paper variant="outlined" sx={{ p: 2, bgcolor: 'background.default' }}>
              <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                {overallSummary}
              </Typography>
            </Paper>
          </Box>
        )}

        <Divider sx={{ mb: 4 }} />

        {/* Parameter Breakdown */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="h6" gutterBottom>
            Parameter Breakdown
          </Typography>
          {Object.entries(tickerData.parameters || {}).map(([paramName, paramData]) => (
            <Paper 
              key={paramName} 
              variant="outlined" 
              sx={{ p: 2, mb: 2 }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                <Typography variant="subtitle1" sx={{ flexGrow: 1 }}>
                  {paramName.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </Typography>
                <Chip
                  label={getFlagLabel(paramData.flag)}
                  color={getFlagColor(paramData.flag)}
                  sx={{ fontWeight: 'bold' }}
                />
              </Box>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                {paramData.explanation}
              </Typography>
              {paramData.evidence && paramData.evidence.length > 0 && (
                <Box sx={{ mt: 2 }}>
                  <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 'bold' }}>
                    Evidence:
                  </Typography>
                  {paramData.evidence.map((evidence, idx) => (
                    <Box key={idx} sx={{ mt: 1, pl: 2 }}>
                      <Typography variant="caption" color="text.secondary">
                        <strong>{evidence.source_type}:</strong> {evidence.snippet}
                      </Typography>
                    </Box>
                  ))}
                </Box>
              )}
            </Paper>
          ))}
        </Box>

        <Divider sx={{ mb: 4 }} />

        {/* Full AI Response */}
        {hasFullAIResponse && (
          <Box>
            <Accordion expanded={jsonExpanded} onChange={(e, isExpanded) => setJsonExpanded(isExpanded)}>
              <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <CodeIcon />
                  <Typography variant="h6">
                    Full AI Response (JSON)
                  </Typography>
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Paper 
                  variant="outlined" 
                  sx={{ 
                    p: 2, 
                    bgcolor: '#f5f5f5',
                    overflow: 'auto',
                    maxHeight: '600px'
                  }}
                >
                  <pre style={{ 
                    margin: 0, 
                    fontFamily: 'monospace',
                    fontSize: '0.875rem',
                    whiteSpace: 'pre-wrap',
                    wordBreak: 'break-word'
                  }}>
                    {formatJSON(tickerData.full_ai_response)}
                  </pre>
                </Paper>
              </AccordionDetails>
            </Accordion>
          </Box>
        )}

        {!hasFullAIResponse && (
          <Box sx={{ mt: 2 }}>
            <Typography variant="body2" color="text.secondary">
              Full AI response not available for this analysis.
            </Typography>
          </Box>
        )}
      </Paper>
    </Container>
  );
}
