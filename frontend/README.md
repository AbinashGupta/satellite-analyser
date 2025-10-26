# Satellite Analyser Frontend

React-based web UI for the Satellite Analyser stock analysis system.

## Features

- Single ticker analysis with real-time WebSocket updates
- Bulk CSV upload for multiple tickers
- Parameter selection interface
- Interactive results visualization
- Download reports as CSV or HTML

## Installation

```bash
cd frontend
npm install
```

## Running the Development Server

```bash
# From project root
bash scripts/start_frontend.sh

# Or from frontend directory
npm start
```

The app will open at http://localhost:3000

## Building for Production

```bash
npm run build
```

## Environment Variables

Create `.env.development` file:

```
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000
```

For production, create `.env.production` with appropriate URLs.

## Project Structure

```
src/
├── App.js                      # Main app with routing
├── services/
│   ├── api.js                  # REST API client
│   ├── websocket.js            # WebSocket client
│   └── auth.js                 # Auth placeholder
├── pages/
│   ├── HomePage.js             # Main page with mode selection
│   ├── SingleAnalysisPage.js   # Real-time single ticker analysis
│   └── ResultsPage.js          # Bulk analysis results
└── components/
    ├── LoadingSpinner.js       # Progress indicator
    ├── ParameterSelector.js    # Checkbox group for parameters
    ├── TickerInput.js          # Ticker input field
    └── CSVUpload.js            # CSV file upload
```

## Features

### Single Ticker Analysis

1. Enter stock ticker
2. Select parameters to analyze
3. Click "Analyze"
4. View real-time progress as each parameter completes
5. See results immediately

### Bulk CSV Analysis

1. Upload CSV file with "ticker" column
2. Select parameters to analyze
3. Click "Analyze"
4. View progress bar
5. Download results when complete

## WebSocket Integration

The frontend uses WebSocket for single ticker analysis to provide real-time updates:

```javascript
import { AnalysisWebSocket } from './services/websocket';

const ws = new AnalysisWebSocket(
  handleMessage,  // Called for each message
  handleError,    // Called on error
  handleClose     // Called when connection closes
);

ws.connect();
ws.send({ ticker: 'RELIANCE', selected_parameters: [...] });
```

## Customization

### Theme

Edit `src/App.js` to customize Material-UI theme:

```javascript
const theme = createTheme({
  palette: {
    primary: { main: '#1976d2' },
    secondary: { main: '#dc004e' },
  },
});
```

### Colors

- Green (+1): Positive signal
- Yellow (0): Neutral signal
- Red (-1): Negative signal

## Available Scripts

- `npm start` - Run development server
- `npm test` - Run tests
- `npm run build` - Build for production
- `npm run eject` - Eject from Create React App (irreversible)

## Dependencies

- React 18
- React Router DOM - Routing
- Material-UI (MUI) - UI components
- Axios - HTTP client
- WebSocket API - Real-time communication

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Notes

- WebSocket connection auto-reconnects on failure
- Results are cached in component state
- No authentication required (placeholder included for future)
