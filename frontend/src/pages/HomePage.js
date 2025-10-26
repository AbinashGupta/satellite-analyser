/**
 * Home page with single ticker and bulk CSV analysis options
 */

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Paper,
  Typography,
  Tabs,
  Tab,
  Box,
  Button,
  Alert
} from '@mui/material';
import { api } from '../services/api';
import TickerInput from '../components/TickerInput';
import CSVUpload from '../components/CSVUpload';
import ParameterSelector from '../components/ParameterSelector';

function TabPanel({ children, value, index }) {
  return (
    <div role="tabpanel" hidden={value !== index}>
      {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
    </div>
  );
}

export default function HomePage() {
  const navigate = useNavigate();
  const [tabValue, setTabValue] = useState(0);
  const [parameters, setParameters] = useState([]);
  const [selectedParameters, setSelectedParameters] = useState([]);
  const [ticker, setTicker] = useState('');
  const [csvData, setCsvData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadParameters();
  }, []);

  const loadParameters = async () => {
    try {
      const response = await api.getParameters();
      setParameters(response.data);
      // Select all by default
      setSelectedParameters(response.data.map(p => p.id));
    } catch (err) {
      setError('Failed to load parameters');
    }
  };

  const handleSingleAnalysis = () => {
    if (!ticker) {
      setError('Please enter a ticker symbol');
      return;
    }
    if (selectedParameters.length === 0) {
      setError('Please select at least one parameter');
      return;
    }

    // Navigate to single analysis page
    navigate('/analyze-single', {
      state: { ticker, selectedParameters }
    });
  };

  const handleBulkAnalysis = async () => {
    if (!csvData) {
      setError('Please upload a CSV file');
      return;
    }
    if (selectedParameters.length === 0) {
      setError('Please select at least one parameter');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Convert CSV to base64
      const csvBase64 = btoa(csvData);
      
      const response = await api.startBulkAnalysis({
        csv_data: csvBase64,
        selected_parameters: selectedParameters
      });

      // Navigate to results page
      navigate(`/results/${response.data.job_id}`);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start analysis');
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h3" gutterBottom align="center">
        Satellite Analyser
      </Typography>
      <Typography variant="subtitle1" gutterBottom align="center" color="text.secondary">
        AI-Powered Stock Analysis System
      </Typography>

      <Paper sx={{ mt: 4, p: 3 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="Single Ticker" />
          <Tab label="Bulk CSV Upload" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Box sx={{ mt: 2 }}>
            <TickerInput
              value={ticker}
              onChange={setTicker}
              error={!!error && !ticker}
            />
          </Box>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <CSVUpload onFileSelect={setCsvData} />
        </TabPanel>

        <Box sx={{ mt: 4 }}>
          <ParameterSelector
            parameters={parameters}
            selected={selectedParameters}
            onChange={setSelectedParameters}
          />
        </Box>

        {error && (
          <Alert severity="error" sx={{ mt: 3 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ mt: 3, textAlign: 'center' }}>
          <Button
            variant="contained"
            size="large"
            onClick={tabValue === 0 ? handleSingleAnalysis : handleBulkAnalysis}
            disabled={loading || selectedParameters.length === 0}
          >
            {loading ? 'Starting...' : 'Analyze'}
          </Button>
        </Box>
      </Paper>
    </Container>
  );
}

