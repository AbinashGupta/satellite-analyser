# 🐛 Debugging Setup Complete!

Your Satellite Analyser project is now fully configured for debugging in Cursor/VSCode.

## 📁 What Was Added

### Configuration Files
- ✅ `.vscode/launch.json` - Debug configurations for FastAPI, tests, and more
- ✅ `.vscode/settings.json` - Python and debugging settings
- ✅ `.vscode/extensions.json` - Recommended extensions

### Documentation
- 📖 `DEBUGGING_GUIDE.md` - Comprehensive debugging guide
- 🎯 `.vscode/DEBUG_QUICK_REFERENCE.md` - Quick keyboard shortcuts
- 🖼️ `.vscode/CURSOR_DEBUG_SETUP.md` - Visual setup guide with examples

### Scripts
- 🔧 `scripts/setup_debugging.sh` - Automated debugpy installation

### Dependencies
- 📦 Added `debugpy>=1.8.0` to `requirements.txt`

## 🚀 Quick Start (3 Steps)

### 1. Install Debugpy
```bash
./scripts/setup_debugging.sh
```

### 2. Install Extensions
- Cursor will prompt you to install recommended extensions
- Click **"Install All"**
- Or press `Cmd+Shift+P` → "Show Recommended Extensions"

### 3. Start Debugging
1. Open `parameters/sector_analyser.py`
2. Click left of line 84 to set a breakpoint (red dot appears)
3. Press `F5` (or click Debug panel → green play button)
4. Select **"Python: FastAPI Backend"**
5. Make an API call from browser
6. Code pauses at breakpoint! 🎉

## 📚 Documentation Guide

Choose the right guide for your needs:

| Document | Best For | Read Time |
|----------|----------|-----------|
| `.vscode/CURSOR_DEBUG_SETUP.md` | **First-time setup** with screenshots | 5 min |
| `.vscode/DEBUG_QUICK_REFERENCE.md` | **Quick keyboard shortcuts** | 1 min |
| `DEBUGGING_GUIDE.md` | **Comprehensive reference** | 15 min |

## 🎯 Available Debug Configurations

Open Debug panel (`Cmd+Shift+D`) and choose:

1. **Python: FastAPI Backend** ⭐ (Recommended)
   - Debug API calls from browser
   - Auto-reload on code changes
   - Perfect for web development

2. **Python: FastAPI Backend (No Reload)**
   - Faster debugging without auto-reload
   - Use when auto-reload causes issues

3. **Python: Current File**
   - Debug any Python file directly
   - Great for testing individual modules

4. **Python: Test Sector Analyser**
   - Debug sector analyser test script
   - Pre-configured for `scripts/test_sector_analyser.py`

5. **Python: Pytest Current File**
   - Debug pytest tests
   - Breakpoints work in both tests and source code

6. **Python: Attach to Running Process**
   - Advanced: Attach to already-running process
   - Requires `debugpy.listen()` in code

## 🔥 Common Use Cases

### Debug an API Call
```
1. Set breakpoint in sector_analyser.py (line 84)
2. F5 → Select "Python: FastAPI Backend"
3. Open browser → Make API request
4. Inspect variables when paused
```

### Debug Specific Ticker
```
1. Right-click breakpoint → "Edit Breakpoint"
2. Add condition: ticker == "RELIANCE"
3. Only breaks for that ticker
```

### Debug Tests
```
1. Open test file: tests/test_parameters/test_sector_analyser.py
2. Set breakpoints in test and source code
3. F5 → Select "Python: Pytest Current File"
4. Step through test execution
```

## 🎮 Essential Keyboard Shortcuts

| Action | Mac | Windows/Linux |
|--------|-----|---------------|
| **Start/Continue** | `F5` | `F5` |
| **Step Over** | `F10` | `F10` |
| **Step Into** | `F11` | `F11` |
| **Step Out** | `Shift+F11` | `Shift+F11` |
| **Toggle Breakpoint** | `F9` | `F9` |
| **Stop** | `Shift+F5` | `Shift+F5` |
| **Restart** | `Cmd+Shift+F5` | `Ctrl+Shift+F5` |
| **Debug Panel** | `Cmd+Shift+D` | `Ctrl+Shift+D` |

## 🛠️ Debugging Features

### Breakpoints
- **Regular**: Click in gutter (left of line numbers)
- **Conditional**: Right-click → "Edit Breakpoint" → Add condition
- **Logpoint**: Right-click → "Add Logpoint" → Logs without pausing

### Inspection
- **Variables Panel**: See all variables at current execution point
- **Watch Panel**: Monitor specific expressions
- **Hover**: Hover over any variable to see its value
- **Debug Console**: Type expressions to evaluate them

### Navigation
- **Call Stack**: See how you got to current line
- **Step Over** (`F10`): Execute current line
- **Step Into** (`F11`): Enter function calls
- **Step Out** (`Shift+F11`): Exit current function

## 🎓 Learning Path

### Beginner (Day 1)
1. Read: `.vscode/CURSOR_DEBUG_SETUP.md`
2. Set a simple breakpoint
3. Start debugger with `F5`
4. Practice: Step Over (`F10`) and Continue (`F5`)

### Intermediate (Day 2-3)
1. Try conditional breakpoints
2. Use Watch panel to monitor variables
3. Experiment with Debug Console
4. Debug a full API request end-to-end

### Advanced (Week 1+)
1. Debug async code
2. Use logpoints instead of print statements
3. Attach to running processes
4. Debug multi-threaded code

## 🔍 Example: Debug Sector Analysis

Let's debug a sector analysis request:

```python
# 1. Set breakpoint in parameters/sector_analyser.py

async def analyse(self, ticker: str, company_name: Optional[str] = None):
    logger.info(f"Starting comprehensive sector analysis for {ticker}")
    
    # Breakpoint here ⭕
    sector_info = self._identify_sector(ticker)
    
    # When paused, inspect:
    # - ticker variable
    # - self.sector_config
    # - Step into _identify_sector to see how it works
```

**Steps:**
1. Click line 84 to set breakpoint
2. `F5` → Start "Python: FastAPI Backend"
3. Browser → Analyze "RELIANCE"
4. Execution pauses at breakpoint
5. Inspect `ticker` in Variables panel
6. Press `F11` to step into `_identify_sector()`
7. See how sector identification works
8. Press `F5` to continue

## 🆘 Troubleshooting

### Breakpoint Not Hit?
- ✅ Is debugger running? (Look for debug toolbar)
- ✅ Is code path executed?
- ✅ Right Python interpreter selected?

### Module Not Found?
- ✅ Activate venv: `source venv/bin/activate`
- ✅ Check interpreter: `Cmd+Shift+P` → "Python: Select Interpreter"
- ✅ Restart debugger

### Port Already in Use?
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Extensions Not Working?
- ✅ Reload window: `Cmd+Shift+P` → "Developer: Reload Window"
- ✅ Restart Cursor
- ✅ Check extensions are enabled

## 💡 Pro Tips

1. **Use `F10` (Step Over) most of the time** - Faster than stepping into every function
2. **Conditional breakpoints save time** - Only break when specific conditions are met
3. **Watch panel is your friend** - Monitor important variables automatically
4. **Debug Console is powerful** - Evaluate any expression while paused
5. **Logpoints > print statements** - No need to modify code for logging
6. **`justMyCode: false`** - Already configured to debug into libraries

## 🎉 You're Ready!

Everything is set up and ready to go. Just:

1. ✅ Run setup script: `./scripts/setup_debugging.sh`
2. ✅ Install extensions (Cursor will prompt you)
3. ✅ Set a breakpoint
4. ✅ Press `F5`
5. ✅ Start debugging!

## 📖 Additional Resources

- [VSCode Python Debugging](https://code.visualstudio.com/docs/python/debugging)
- [Debugpy GitHub](https://github.com/microsoft/debugpy)
- [FastAPI Debugging](https://fastapi.tiangolo.com/tutorial/debugging/)

## 🤝 Need Help?

If you encounter issues:
1. Check the troubleshooting sections in the guides
2. Verify all extensions are installed and enabled
3. Make sure virtual environment is activated
4. Try restarting Cursor/VSCode

Happy Debugging! 🐛✨

---

**Quick Links:**
- 🎯 [Quick Reference](.vscode/DEBUG_QUICK_REFERENCE.md)
- 🖼️ [Visual Setup Guide](.vscode/CURSOR_DEBUG_SETUP.md)
- 📖 [Comprehensive Guide](DEBUGGING_GUIDE.md)

