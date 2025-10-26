# 👆 Where to Click - Visual Guide

## 🎯 Step-by-Step: Your First Debug Session

### Step 1: Open the Debug Panel

**Where to click:**
```
Look at the LEFT SIDEBAR → Click the icon that looks like: 🐛▶️
(It's a bug with a play button)

OR press: Cmd+Shift+D (Mac) / Ctrl+Shift+D (Windows)
```

**You'll see:**
```
┌─────────────────────────────────┐
│ RUN AND DEBUG                   │  ← This panel opens
│                                 │
│ [Python: FastAPI Backend    ▼] │
│ [▶ Start Debugging]             │
└─────────────────────────────────┘
```

---

### Step 2: Set a Breakpoint

**Where to click:**
```
1. Open file: parameters/sector_analyser.py
2. Find line 84
3. Look at the LEFT GUTTER (left of the line number)
4. Click in the empty space

   Line │ Code
   ─────┼────────────────────────────
     82 │     try:
     83 │         # Step 1: Identify the sector
     84 ⭕         sector_info = self._identify_sector(ticker)
        ↑
        Click here in the gutter!
```

**You'll see:**
```
A RED DOT appears ⭕
That's your breakpoint!
```

---

### Step 3: Start Debugging

**Where to click:**
```
Option A: Press F5 on your keyboard

Option B: Click the green play button
┌─────────────────────────────────┐
│ RUN AND DEBUG                   │
│                                 │
│ [Python: FastAPI Backend    ▼] │
│ [▶ Start Debugging]             │  ← Click this green button
└─────────────────────────────────┘
```

**You'll see:**
```
Terminal opens and shows:
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.

Debug toolbar appears at top:
[▶] [↷] [↓] [↑] [⟲] [■]
```

---

### Step 4: Make an API Call

**Where to go:**
```
1. Open browser
2. Go to: http://localhost:3000
3. Type in ticker: RELIANCE
4. Click: [Analyze] button
```

---

### Step 5: Code Pauses at Breakpoint!

**What you'll see:**
```
1. Cursor automatically switches to the file
2. Line 84 is HIGHLIGHTED in yellow
3. Debug toolbar is active at top
4. Variables panel shows current values

   Line │ Code
   ─────┼────────────────────────────
     82 │     try:
     83 │         # Step 1: Identify the sector
     84 ⭕  →      sector_info = self._identify_sector(ticker)
        ↑  ↑
        │  └─ Yellow highlight (execution paused here)
        └─ Red dot (your breakpoint)
```

---

### Step 6: Inspect Variables

**Where to look:**
```
LEFT SIDEBAR → VARIABLES section

┌─────────────────────────────────┐
│ VARIABLES                       │
│ ▼ Locals                        │  ← Click to expand
│   ticker: "RELIANCE"            │  ← See values here!
│   self: SectorAnalyser          │
│   company_name: None            │
│   detailed: False               │
└─────────────────────────────────┘
```

**Or hover:**
```
Move mouse over any variable in the code
A popup shows its value!
```

---

### Step 7: Step Through Code

**Where to click:**
```
Look at the DEBUG TOOLBAR at the top:

[▶ Continue] [↷ Step Over] [↓ Step Into] [↑ Step Out] [⟲ Restart] [■ Stop]
   F5            F10           F11          Shift+F11

Most used:
- Click [↷ Step Over] or press F10 → Execute current line, move to next
- Click [▶ Continue] or press F5 → Run until next breakpoint
```

---

## 🎮 Debug Toolbar Explained

```
┌────────────────────────────────────────────────────────┐
│  [▶]     [↷]        [↓]        [↑]       [⟲]    [■]   │
│   │       │          │          │         │       │    │
│   │       │          │          │         │       └─ Stop (Shift+F5)
│   │       │          │          │         └─ Restart (Cmd+Shift+F5)
│   │       │          │          └─ Step Out (Shift+F11)
│   │       │          └─ Step Into (F11)
│   │       └─ Step Over (F10) ← USE THIS MOST
│   └─ Continue (F5)
└────────────────────────────────────────────────────────┘
```

**What each button does:**

1. **Continue (F5)**: Run until next breakpoint
2. **Step Over (F10)**: Execute current line, don't enter functions ⭐ MOST USED
3. **Step Into (F11)**: Enter into function calls
4. **Step Out (Shift+F11)**: Finish current function and return
5. **Restart**: Restart the debugger
6. **Stop**: Stop debugging

---

## 📊 Debug Panels - Where to Find What

### Left Sidebar (when Debug panel is open)

```
┌─────────────────────────────────┐
│ RUN AND DEBUG                   │
│ ─────────────────────────────── │
│                                 │
│ 1️⃣ CONFIGURATION DROPDOWN       │
│ [Python: FastAPI Backend    ▼] │  ← Select what to debug
│ [▶ Start Debugging]             │
│                                 │
│ 2️⃣ VARIABLES                    │
│ ▼ Locals                        │  ← See all variables
│   ticker: "RELIANCE"            │
│   sector_info: {...}            │
│                                 │
│ 3️⃣ WATCH                        │
│ + Add Expression                │  ← Monitor specific values
│   len(company_news)             │
│                                 │
│ 4️⃣ CALL STACK                   │
│ ▶ analyse (sector_analyser:84) │  ← See execution path
│ ▶ run_analysis (runner.py:123) │
│                                 │
│ 5️⃣ BREAKPOINTS                  │
│ ☑ sector_analyser.py:84        │  ← Manage breakpoints
│ ☐ sector_analyser.py:103       │
└─────────────────────────────────┘
```

### Bottom Panel

```
┌─────────────────────────────────────────────┐
│ TERMINAL │ DEBUG CONSOLE │ PROBLEMS │ ...  │
│ ──────────────────────────────────────────  │
│                                             │
│ DEBUG CONSOLE ← Click this tab             │
│ > ticker                                    │
│ "RELIANCE"                                  │
│ > type(sector_info)                         │
│ <class 'dict'>                              │
│ >                                           │  ← Type here!
└─────────────────────────────────────────────┘
```

---

## 🎯 Common Tasks - Where to Click

### Task: Add a Breakpoint
```
📍 Click: Left gutter (left of line number)
🔴 See: Red dot appears
```

### Task: Remove a Breakpoint
```
📍 Click: The red dot
❌ See: Red dot disappears
```

### Task: Conditional Breakpoint
```
📍 Right-click: The red dot
📍 Select: "Edit Breakpoint..."
📍 Choose: "Expression"
📍 Type: ticker == "INFY"
✅ See: Red dot with equals sign inside
```

### Task: See Variable Value
```
Option 1: Hover mouse over variable in code
Option 2: Look in VARIABLES panel (left sidebar)
Option 3: Type in DEBUG CONSOLE (bottom panel)
```

### Task: Step to Next Line
```
📍 Click: [↷] button in toolbar
OR press: F10
```

### Task: Continue to Next Breakpoint
```
📍 Click: [▶] button in toolbar
OR press: F5
```

### Task: Stop Debugging
```
📍 Click: [■] button in toolbar
OR press: Shift+F5
```

### Task: Change Debug Configuration
```
📍 Click: Dropdown in Debug panel
📍 Select: "Python: FastAPI Backend" (or other)
```

### Task: Watch a Variable
```
📍 Click: "+ Add Expression" in WATCH panel
📍 Type: len(company_news)
📍 Press: Enter
✅ See: Value updates as you step through
```

---

## 🔍 Where Things Are Located

### Top of Editor
```
┌────────────────────────────────────────────┐
│ File  Edit  View  ...                     │
│ ────────────────────────────────────────── │
│                                            │
│ [▶] [↷] [↓] [↑] [⟲] [■]  ← Debug toolbar │
│                                            │
│ parameters/sector_analyser.py              │
│                                            │
│   Line │ Code                              │
│   ─────┼────────────────────────           │
│     84 ⭕  →  sector_info = ...            │
│        ↑  ↑                                │
│        │  └─ Current line (yellow)         │
│        └─ Breakpoint (red dot)             │
└────────────────────────────────────────────┘
```

### Left Sidebar
```
┌──────┐
│  📁  │  ← Files
│  🔍  │  ← Search
│  ⎇   │  ← Source Control
│ 🐛▶️ │  ← Debug (CLICK THIS!)
│  ⚙️  │  ← Settings
└──────┘
```

### Bottom Panel
```
┌─────────────────────────────────────┐
│ TERMINAL │ DEBUG CONSOLE │ ...     │  ← Click tabs
└─────────────────────────────────────┘
```

### Bottom Right Corner
```
┌─────────────────────────────────────┐
│                    Python 3.13 venv │  ← Python interpreter
└─────────────────────────────────────┘
```

---

## 🎬 Complete Workflow - Every Click

Let's debug a request from start to finish:

### 1. Open Debug Panel
```
👆 Click: 🐛▶️ icon in left sidebar
OR press: Cmd+Shift+D
```

### 2. Open File
```
👆 Click: 📁 icon in left sidebar
👆 Navigate to: parameters/sector_analyser.py
👆 Click: The file to open it
```

### 3. Set Breakpoint
```
👆 Find: Line 84
👆 Click: Left gutter (left of line number)
✅ See: Red dot ⭕
```

### 4. Select Configuration
```
👆 Click: Dropdown in Debug panel
👆 Select: "Python: FastAPI Backend"
```

### 5. Start Debugging
```
👆 Click: Green [▶ Start Debugging] button
OR press: F5
✅ See: Terminal opens, server starts
```

### 6. Make Request
```
👆 Open: Browser → http://localhost:3000
👆 Type: RELIANCE
👆 Click: [Analyze] button
```

### 7. Breakpoint Hits!
```
✅ See: Code pauses at line 84
✅ See: Yellow highlight on current line
✅ See: Debug toolbar active
```

### 8. Inspect Variables
```
👆 Look at: VARIABLES panel (left sidebar)
👆 Or hover: Over variables in code
👆 Or type: In DEBUG CONSOLE (bottom)
```

### 9. Step Through
```
👆 Click: [↷] Step Over button
OR press: F10
✅ See: Moves to next line
Repeat until you understand the flow
```

### 10. Continue
```
👆 Click: [▶] Continue button
OR press: F5
✅ See: Runs until next breakpoint or completion
```

### 11. Stop
```
👆 Click: [■] Stop button
OR press: Shift+F5
✅ See: Debug session ends
```

---

## 💡 Pro Tips - Quick Clicks

### Quick Tip 1: Toggle Breakpoint
```
📍 Press: F9 (with cursor on any line)
🔴 Effect: Adds/removes breakpoint instantly
```

### Quick Tip 2: Run to Cursor
```
📍 Right-click: Any line
📍 Select: "Run to Cursor"
🚀 Effect: Runs until that line (temporary breakpoint)
```

### Quick Tip 3: Restart Quickly
```
📍 Press: Cmd+Shift+F5 (Mac) / Ctrl+Shift+F5 (Windows)
🔄 Effect: Restarts debugger instantly
```

### Quick Tip 4: Jump to Line
```
📍 Press: Cmd+G (Mac) / Ctrl+G (Windows)
📍 Type: Line number
⚡ Effect: Jumps to that line
```

---

## 🎯 Remember These Locations

```
🐛▶️  Left sidebar → Debug panel
⭕   Left gutter → Set breakpoints
[▶]  Top toolbar → Debug controls
📊   Left sidebar → Variables/Watch/Call Stack
💻   Bottom panel → Debug Console
```

---

## 🆘 Can't Find Something?

### Can't find Debug panel?
```
👆 Click: 🐛▶️ icon in left sidebar
OR press: Cmd+Shift+D
```

### Can't find Debug toolbar?
```
✓ Start debugging first (F5)
✓ Toolbar appears at top of editor
```

### Can't find Variables panel?
```
✓ Open Debug panel (Cmd+Shift+D)
✓ Start debugging (F5)
✓ Pause at breakpoint
✓ Look in left sidebar
```

### Can't find Debug Console?
```
✓ Look at bottom panel
✓ Click "DEBUG CONSOLE" tab
✓ If not visible: View → Debug Console
```

---

**Now you know exactly where to click! 🎯**

Start with Step 1 and follow along. You'll be debugging in no time! 🚀

