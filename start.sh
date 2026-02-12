#!/bin/bash

# Quick start script for Compliance & Rules Agent

echo "🚀 Starting Compliance & Rules Agent..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup.sh first"
    exit 1
fi

# Check if .env file exists and has API key
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    exit 1
fi

if grep -q "your_gemini_api_key_here" .env; then
    echo "⚠️  WARNING: Please update your GEMINI_API_KEY in .env file"
    echo "   Edit with: nano .env"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Activate virtual environment
source venv/bin/activate

echo "✓ Virtual environment activated"
echo ""
echo "🌐 Starting server on http://localhost:8000"
echo "📱 Press Ctrl+C to stop the server"
echo ""
echo "📚 Default credentials: admin / admin123"
echo ""

# Start the application
python main.py
