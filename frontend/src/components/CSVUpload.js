/**
 * CSV upload component with drag-and-drop
 */

import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  Button,
  Alert,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';

export default function CSVUpload({ onFileSelect }) {
  const [dragActive, setDragActive] = useState(false);
  const [preview, setPreview] = useState(null);
  const [error, setError] = useState(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = (file) => {
    if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
      setError('Please upload a CSV file');
      return;
    }

    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const text = e.target.result;
        const lines = text.split('\n').filter(line => line.trim());
        const headers = lines[0].split(',').map(h => h.trim());

        if (!headers.includes('ticker')) {
          setError('CSV must have a "ticker" column');
          return;
        }

        // Parse first 5 rows for preview
        const previewData = lines.slice(0, 6).map(line => 
          line.split(',').map(cell => cell.trim())
        );

        setPreview(previewData);
        setError(null);
        onFileSelect(text);
      } catch (err) {
        setError('Error parsing CSV file');
      }
    };
    reader.readAsText(file);
  };

  return (
    <Box>
      <Paper
        sx={{
          p: 4,
          textAlign: 'center',
          border: dragActive ? '2px dashed #1976d2' : '2px dashed #ccc',
          backgroundColor: dragActive ? '#f0f7ff' : 'transparent',
          cursor: 'pointer'
        }}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          id="csv-upload"
          accept=".csv"
          onChange={handleChange}
          style={{ display: 'none' }}
        />
        <label htmlFor="csv-upload">
          <CloudUploadIcon sx={{ fontSize: 60, color: '#1976d2', mb: 2 }} />
          <Typography variant="h6" gutterBottom>
            Drop CSV file here or click to upload
          </Typography>
          <Typography variant="body2" color="text.secondary">
            CSV must have a "ticker" column
          </Typography>
          <Button
            variant="outlined"
            component="span"
            sx={{ mt: 2 }}
          >
            Select File
          </Button>
        </label>
      </Paper>

      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}

      {preview && !error && (
        <Box sx={{ mt: 3 }}>
          <Typography variant="subtitle2" gutterBottom>
            Preview (first 5 rows):
          </Typography>
          <Table size="small">
            <TableHead>
              <TableRow>
                {preview[0].map((header, i) => (
                  <TableCell key={i}><strong>{header}</strong></TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {preview.slice(1).map((row, i) => (
                <TableRow key={i}>
                  {row.map((cell, j) => (
                    <TableCell key={j}>{cell}</TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
          <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
            {preview.length - 1} ticker{preview.length - 1 !== 1 ? 's' : ''} in file
          </Typography>
        </Box>
      )}
    </Box>
  );
}

