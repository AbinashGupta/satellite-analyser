import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme, CssBaseline } from '@mui/material';
import HomePage from './pages/HomePage';
import SingleAnalysisPage from './pages/SingleAnalysisPage';
import ResultsPage from './pages/ResultsPage';
import TickerDetailPage from './pages/TickerDetailPage';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/analyze-single" element={<SingleAnalysisPage />} />
          <Route path="/results/:jobId" element={<ResultsPage />} />
          <Route path="/results/:jobId/ticker/:ticker" element={<TickerDetailPage />} />
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;
