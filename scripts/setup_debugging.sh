#!/bin/bash

# Setup debugging tools for Satellite Analyser

echo "🔧 Setting up debugging tools..."

cd "$(dirname "$0")/.."

# Activate virtual environment
if [ -d "venv" ]; then
    echo "✅ Activating virtual environment..."
    source venv/bin/activate
else
    echo "❌ Error: Virtual environment not found. Please run setup_env.sh first."
    exit 1
fi

# Install debugpy if not already installed
echo "📦 Installing debugpy..."
pip install debugpy>=1.8.0

# Verify installation
if python -c "import debugpy" 2>/dev/null; then
    echo "✅ debugpy installed successfully!"
else
    echo "❌ Failed to install debugpy"
    exit 1
fi

# Check if VSCode/Cursor extensions are recommended
if [ -f ".vscode/extensions.json" ]; then
    echo "✅ VSCode/Cursor extensions configured"
else
    echo "⚠️  Warning: .vscode/extensions.json not found"
fi

# Check if launch.json exists
if [ -f ".vscode/launch.json" ]; then
    echo "✅ Debug configurations ready"
else
    echo "⚠️  Warning: .vscode/launch.json not found"
fi

echo ""
echo "🎉 Debugging setup complete!"
echo ""
echo "📚 Next steps:"
echo "   1. Open Cursor/VSCode"
echo "   2. Install recommended extensions (Cmd+Shift+P → 'Show Recommended Extensions')"
echo "   3. Open Debug panel (Cmd+Shift+D)"
echo "   4. Select 'Python: FastAPI Backend' from dropdown"
echo "   5. Set breakpoints in your code (click left of line numbers)"
echo "   6. Press F5 to start debugging"
echo ""
echo "📖 For detailed instructions, see: DEBUGGING_GUIDE.md"
echo ""

