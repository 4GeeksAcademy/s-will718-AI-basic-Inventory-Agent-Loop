#!/bin/bash
# Start script for the inventory agent system

echo "🚀 Starting AI Inventory Agent System..."
echo ""

# Check if API is already running
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "✓ API is already running on http://localhost:8000"
else
    echo "Starting FastAPI server..."
    uv run api.py &
    API_PID=$!
    echo "✓ API started (PID: $API_PID)"
    sleep 2
fi

# Check if OPENAI_API_KEY is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo ""
    echo "⚠️  OPENAI_API_KEY not set!"
    echo "Please set it with:"
    echo "  export OPENAI_API_KEY='sk-...'"
    echo ""
    exit 1
fi

echo ""
echo "✓ Starting agent..."
echo ""

uv run agent.py
