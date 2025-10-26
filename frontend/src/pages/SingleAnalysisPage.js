/**
 * Single ticker analysis page with real-time WebSocket updates
 */

import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  Chip,
  Button,
  Alert,
  List,
  ListItem,
  ListItemText,
  Link
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { AnalysisWebSocket } from '../services/websocket';
import LoadingSpinner from '../components/LoadingSpinner';

export default function SingleAnalysisPage() {
  const location = useLocation();
  const navigate = useNavigate();
  const { ticker, selectedParameters } = location.state || {};

  const [status, setStatus] = useState('connecting');
  const [progress, setProgress] = useState(0);
  const [currentParameter, setCurrentParameter] = useState('');
  const [results, setResults] = useState({});
  const [error, setError] = useState(null);
  const [hasStarted, setHasStarted] = useState(false);

  useEffect(() => {
    if (!ticker || !selectedParameters) {
      navigate('/');
      return;
    }

    const ws = new AnalysisWebSocket(
      handleMessage,
      handleError,
      handleClose
    );

    ws.connect();

    // Send analysis request when connected
    setTimeout(() => {
      ws.send({
        ticker: ticker,
        selected_parameters: selectedParameters
      });
    }, 500);

    return () => ws.close();
  }, [ticker, selectedParameters, navigate]);

  const handleMessage = (message) => {
    switch (message.type) {
      case 'started':
        setStatus('analyzing');
        setHasStarted(true);
        setError(null); // Clear any connection errors
        break;
      case 'parameter_progress':
        setCurrentParameter(message.data.parameter);
        setProgress(message.data.progress);
        break;
      case 'parameter_complete':
        setResults(prev => ({
          ...prev,
          [message.data.parameter]: message.data.result
        }));
        break;
      case 'completed':
        setStatus('completed');
        setProgress(100);
        break;
      case 'error':
        setError(message.data.message);
        setStatus('error');
        break;
      default:
        break;
    }
  };

  const handleError = (error) => {
    console.error('WebSocket error:', error);
    // Only show error if analysis hasn't started or has already started
    // This prevents showing errors during initial connection/handshake
    if (hasStarted) {
      setError('Connection error occurred during analysis');
      setStatus('error');
    }
    // If not started yet, keep showing loading state
  };

  const handleClose = () => {
    // Only show error if we were actively analyzing
    // This prevents false errors during normal completion or initial connection
    if (status === 'analyzing' && hasStarted) {
      setError('Connection closed unexpectedly');
      setStatus('error');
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

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate('/')}
        sx={{ mb: 2 }}
      >
        Back to Home
      </Button>

      <Paper sx={{ p: 3 }}>
        <Typography variant="h4" gutterBottom>
          Analyzing: {ticker}
        </Typography>

        {(status === 'connecting' || status === 'analyzing') && !error && (
          <LoadingSpinner
            progress={progress}
            message={
              status === 'connecting' 
                ? 'Connecting to analysis service...' 
                : `Analyzing ${currentParameter || 'parameters'}...`
            }
          />
        )}

        {error && status === 'error' && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        {Object.keys(results).length > 0 && (
          <Box sx={{ mt: 4 }}>
            <Typography variant="h5" gutterBottom>
              Results
            </Typography>
            <Grid container spacing={2}>
              {Object.entries(results).map(([paramName, result]) => (
                <Grid item xs={12} md={6} key={paramName}>
                  <Card variant="outlined">
                    <CardContent>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                        <Typography variant="h6">
                          {result.parameter_name.replace(/_/g, ' ').toUpperCase()}
                        </Typography>
                        <Chip
                          label={getFlagLabel(result.flag)}
                          color={getFlagColor(result.flag)}
                          size="large"
                        />
                      </Box>
                      
                      <Typography variant="body2" paragraph>
                        {result.explanation}
                      </Typography>

                      {result.evidence && result.evidence.length > 0 && (
                        <>
                          <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
                            Evidence ({result.evidence.length} sources):
                          </Typography>
                          <List dense>
                            {result.evidence.map((ev, idx) => (
                              <ListItem key={idx} sx={{ py: 0.5 }}>
                                <ListItemText
                                  primary={
                                    ev.source_id && ev.source_id.startsWith('http') ? (
                                      <Link 
                                        href={ev.source_id} 
                                        target="_blank" 
                                        rel="noopener"
                                        sx={{ fontSize: '0.875rem' }}
                                      >
                                        {ev.snippet}
                                      </Link>
                                    ) : (
                                      <Typography variant="body2">{ev.snippet}</Typography>
                                    )
                                  }
                                  secondary={
                                    <Chip 
                                      label={ev.source_type.replace(/_/g, ' ')} 
                                      size="small" 
                                      variant="outlined"
                                      sx={{ mt: 0.5, fontSize: '0.7rem' }}
                                    />
                                  }
                                />
                              </ListItem>
                            ))}
                          </List>
                        </>
                      )}

                      {result.confidence && (
                        <Typography variant="caption" color="text.secondary">
                          Confidence: {(result.confidence * 100).toFixed(0)}%
                        </Typography>
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          </Box>
        )}

        {status === 'completed' && (
          <Box sx={{ mt: 3, textAlign: 'center' }}>
            <Typography variant="h6" gutterBottom color="success.main">
              Analysis Complete!
            </Typography>
            <Button
              variant="contained"
              onClick={() => navigate('/')}
              sx={{ mt: 2 }}
            >
              Analyze Another Ticker
            </Button>
          </Box>
        )}
      </Paper>
    </Container>
  );
}

