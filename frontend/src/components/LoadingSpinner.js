/**
 * Loading spinner with progress indicator
 */

import React from 'react';
import { Box, CircularProgress, Typography, LinearProgress } from '@mui/material';

export default function LoadingSpinner({ progress, message }) {
  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '400px',
        padding: 4
      }}
    >
      <CircularProgress
        variant="determinate"
        value={progress}
        size={100}
        thickness={4}
        sx={{ mb: 3 }}
      />
      <Typography variant="h5" gutterBottom>
        {message || 'Analyzing...'}
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {progress}% complete
      </Typography>
      <Box sx={{ width: '300px', mt: 2 }}>
        <LinearProgress variant="determinate" value={progress} />
      </Box>
    </Box>
  );
}

