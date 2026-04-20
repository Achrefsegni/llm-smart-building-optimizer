#!/bin/bash

# Smart Building Optimizer - Quick Start

echo "🏢 Smart Building Energy Optimizer"
echo "=================================="

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama not found. Please install from https://ollama.ai"
    exit 1
fi

# Start Ollama service
echo "🚀 Starting Ollama service..."
ollama serve &
OLLAMA_PID=$!

# Wait for Ollama to start
sleep 5

# Pull required model
echo "📥 Pulling Llama2 model..."
ollama pull llama2

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating project structure..."
mkdir -p data logs models

# Run setup
echo "⚙️  Running setup..."
python scripts/setup_ollama.py

# Start the optimizer
echo "🏁 Starting Smart Building Optimizer..."
echo ""
echo "Choose mode:"
echo "1. Simulation Mode (cli)"
echo "2. API Mode"
echo "3. Both"
echo ""
read -p "Select (1-3): " mode

case $mode in
    1)
        python src/main.py
        ;;
    2)
        uvicorn src.api.fastapi_app:app --host 0.0.0.0 --port 8000 --reload
        ;;
    3)
        # Run API in background and simulation in foreground
        uvicorn src.api.fastapi_app:app --host 0.0.0.0 --port 8000 --reload &
        API_PID=$!
        python src/main.py
        kill $API_PID
        ;;
    *)
        echo "Invalid choice"
        ;;
esac

# Cleanup
kill $OLLAMA_PID 2>/dev/null