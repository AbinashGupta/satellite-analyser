/**
 * Ticker input component with validation
 */

import React, { useState } from 'react';
import { TextField, Box } from '@mui/material';

export default function TickerInput({ value, onChange, error, helperText }) {
  const [localValue, setLocalValue] = useState(value || '');

  const handleChange = (e) => {
    const newValue = e.target.value.toUpperCase().trim();
    setLocalValue(newValue);
    onChange(newValue);
  };

  return (
    <Box>
      <TextField
        fullWidth
        label="Stock Ticker"
        value={localValue}
        onChange={handleChange}
        error={error}
        helperText={helperText || 'Enter stock ticker symbol (e.g., RELIANCE, TCS)'}
        placeholder="RELIANCE"
        variant="outlined"
        inputProps={{
          style: { textTransform: 'uppercase' }
        }}
      />
    </Box>
  );
}

