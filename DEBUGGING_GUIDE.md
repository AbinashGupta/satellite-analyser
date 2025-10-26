# Debugging Guide for Satellite Analyser

This guide will help you set up and use debugging tools in Cursor/VSCode for the Satellite Analyser project.

## 🔧 Setup

### 1. Install Required Extensions

The project includes a `.vscode/extensions.json` file with recommended extensions. Cursor/VSCode should prompt you to install them automatically. The essential ones are:

- **Python** (`ms-python.python`) - Core Python support
- **Pylance** (`ms-python.vscode-pylance`) - Fast Python language server
- **Debugpy** (`ms-python.debugpy`) - Python debugger
- **Black Formatter** (`ms-python.black-formatter`) - Code formatting
- **Ruff** (`charliermarsh.ruff`) - Fast Python linter

To install manually:
1. Open Command Palette (`Cmd+Shift+P` on Mac, `Ctrl+Shift+P` on Windows/Linux)
2. Type "Extensions: Show Recommended Extensions"
3. Click "Install All"

### 2. Verify Python Interpreter

1. Open Command Palette (`Cmd+Shift+P`)
2. Type "Python: Select Interpreter"
3. Choose the interpreter from your `venv` folder: `./venv/bin/python`

## 🐛 Debugging the FastAPI Backend

### Method 1: Using the Debug Panel (Recommended)

This is the best way to debug API calls from the browser:

1. **Set Breakpoints**:
   - Open any Python file (e.g., `parameters/sector_analyser.py`)
   - Click in the left gutter (left of line numbers) to set a red breakpoint dot
   - You can set breakpoints anywhere you want to pause execution

2. **Start Debugging**:
   - Go to the Debug panel (click the bug icon on the left sidebar, or press `Cmd+Shift+D`)
   - Select **"Python: FastAPI Backend"** from the dropdown at the top
   - Click the green play button (or press `F5`)

3. **Make API Calls**:
   - The backend will start on `http://localhost:8000`
   - Open your browser and make requests from the frontend
   - When code hits a breakpoint, execution will pause
   - You can now inspect variables, step through code, etc.

4. **Debug Controls**:
   - **Continue** (`F5`): Resume execution until next breakpoint
   - **Step Over** (`F10`): Execute current line and move to next
   - **Step Into** (`F11`): Enter into function calls
   - **Step Out** (`Shift+F11`): Exit current function
   - **Restart** (`Cmd+Shift+F5`): Restart the debugger
   - **Stop** (`Shift+F5`): Stop debugging

### Method 2: FastAPI Backend (No Reload)

If auto-reload is causing issues with breakpoints:

1. Select **"Python: FastAPI Backend (No Reload)"** from the debug dropdown
2. Start debugging with `F5`
3. Note: You'll need to manually restart the debugger after code changes

## 🎯 Debugging Specific Files

### Debug the Sector Analyser Directly

1. Select **"Python: Test Sector Analyser"** from the debug dropdown
2. Set breakpoints in `parameters/sector_analyser.py`
3. Press `F5` to start debugging
4. The test script will run and pause at your breakpoints

### Debug Current File

1. Open any Python file
2. Select **"Python: Current File"** from the debug dropdown
3. Press `F5` to run and debug that file

### Debug Tests with Pytest

1. Open a test file (e.g., `tests/test_parameters/test_sector_analyser.py`)
2. Select **"Python: Pytest Current File"** from the debug dropdown
3. Press `F5` to debug the tests
4. Breakpoints in both test files and source files will work

## 🔍 Debugging Features

### Inspect Variables

When paused at a breakpoint:

1. **Variables Panel** (left sidebar): Shows all local and global variables
2. **Watch Panel**: Add expressions to watch (e.g., `len(articles)`, `sector_info['sector']`)
3. **Hover**: Hover over any variable in the code to see its value
4. **Debug Console**: Type expressions to evaluate them (e.g., `print(ticker)`, `type(result)`)

### Call Stack

The Call Stack panel shows:
- The current execution path
- Click any frame to see variables at that point
- Useful for understanding how you got to the current line

### Breakpoint Types

1. **Regular Breakpoint**: Click in the gutter
2. **Conditional Breakpoint**: Right-click breakpoint → "Edit Breakpoint" → Add condition
   - Example: `ticker == "RELIANCE"` (only breaks when ticker is RELIANCE)
3. **Logpoint**: Like a breakpoint but logs a message instead of pausing
   - Right-click in gutter → "Add Logpoint"
   - Example: `Analyzing {ticker} in sector {sector_info['sector']}`

## 📝 Example Debugging Workflow

### Debugging an API Call from Browser

1. **Set Breakpoints**:
   ```python
   # In parameters/sector_analyser.py, line 84
   sector_info = self._identify_sector(ticker)  # ← Set breakpoint here
   ```

2. **Start Debug Session**:
   - Select "Python: FastAPI Backend"
   - Press `F5`
   - Wait for "Application startup complete" message

3. **Make Request from Browser**:
   - Open frontend in browser
   - Enter a ticker (e.g., "RELIANCE")
   - Click "Analyze"

4. **Debug**:
   - Execution pauses at your breakpoint
   - Inspect `ticker` variable in Variables panel
   - Step through code with `F10`
   - Watch `sector_info` get populated
   - Continue with `F5`

### Debugging a Specific Function

1. **Set Conditional Breakpoint**:
   ```python
   # In parameters/sector_analyser.py, line 269
   def _analyze_with_openai(self, summary, sector_info, ticker, detailed=False):
       # Right-click breakpoint → Edit Breakpoint → Condition: ticker == "INFY"
   ```

2. This breakpoint only triggers when analyzing "INFY"

## 🚀 Advanced Debugging

### Remote Debugging (Attach to Running Process)

If you need to debug a process that's already running:

1. Add this to your code where you want to enable debugging:
   ```python
   import debugpy
   debugpy.listen(("0.0.0.0", 5678))
   print("Waiting for debugger attach...")
   debugpy.wait_for_client()
   ```

2. Start your application normally
3. In Cursor, select "Python: Attach to Running Process"
4. Press `F5`

### Debug Console Commands

When paused at a breakpoint, use the Debug Console:

```python
# Inspect variables
ticker
sector_info
len(company_news)

# Call functions
self._identify_sector("RELIANCE")

# Modify variables (be careful!)
ticker = "INFY"

# Import and use modules
import json
json.dumps(sector_info, indent=2)
```

## 🛠️ Troubleshooting

### Breakpoints Not Working

1. **Check Python Interpreter**: Make sure you selected the correct venv interpreter
2. **Disable "justMyCode"**: Already set to `false` in launch.json
3. **Check PYTHONPATH**: Should include workspace folder (already configured)
4. **Restart Debug Session**: Sometimes needed after code changes

### Debugger Won't Start

1. **Check Virtual Environment**: Make sure venv is activated
2. **Install debugpy**: `pip install debugpy`
3. **Check Port 8000**: Make sure no other process is using it
4. **Check Logs**: Look at the Debug Console for error messages

### Slow Performance

1. **Use "No Reload" Configuration**: Disables auto-reload for faster debugging
2. **Reduce Breakpoints**: Too many breakpoints can slow things down
3. **Disable Inline Values**: Settings → Debug → Inline Values → Off

## 📚 Additional Resources

- [VSCode Python Debugging](https://code.visualstudio.com/docs/python/debugging)
- [Debugpy Documentation](https://github.com/microsoft/debugpy)
- [FastAPI Debugging Guide](https://fastapi.tiangolo.com/tutorial/debugging/)

## 💡 Tips

1. **Use Logpoints** instead of print statements for temporary logging
2. **Conditional Breakpoints** are great for debugging specific cases
3. **Watch Panel** helps track important variables across execution
4. **Debug Console** lets you experiment with code while paused
5. **Step Over** (`F10`) is faster than Step Into when you trust a function
6. **Restart** (`Cmd+Shift+F5`) is faster than Stop + Start

Happy Debugging! 🐛✨

