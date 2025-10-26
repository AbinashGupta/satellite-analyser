/**
 * Parameter selection component with checkboxes
 */

import React from 'react';
import {
  FormControl,
  FormLabel,
  FormGroup,
  FormControlLabel,
  Checkbox,
  Button,
  Box,
  Tooltip,
  Typography
} from '@mui/material';

export default function ParameterSelector({ parameters, selected, onChange }) {
  const handleSelectAll = () => {
    onChange(parameters.map(p => p.id));
  };

  const handleDeselectAll = () => {
    onChange([]);
  };

  const handleToggle = (paramId) => {
    if (selected.includes(paramId)) {
      onChange(selected.filter(id => id !== paramId));
    } else {
      onChange([...selected, paramId]);
    }
  };

  return (
    <FormControl component="fieldset" sx={{ width: '100%' }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <FormLabel component="legend">
          <Typography variant="h6">Select Parameters</Typography>
        </FormLabel>
        <Box>
          <Button size="small" onClick={handleSelectAll} sx={{ mr: 1 }}>
            Select All
          </Button>
          <Button size="small" onClick={handleDeselectAll}>
            Deselect All
          </Button>
        </Box>
      </Box>
      
      <FormGroup>
        {parameters.map((param) => (
          <Tooltip key={param.id} title={param.description} placement="right" arrow>
            <FormControlLabel
              control={
                <Checkbox
                  checked={selected.includes(param.id)}
                  onChange={() => handleToggle(param.id)}
                />
              }
              label={param.name}
            />
          </Tooltip>
        ))}
      </FormGroup>
      
      <Typography variant="caption" color="text.secondary" sx={{ mt: 2 }}>
        {selected.length} parameter{selected.length !== 1 ? 's' : ''} selected
      </Typography>
    </FormControl>
  );
}

