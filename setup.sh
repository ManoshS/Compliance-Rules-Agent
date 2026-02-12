#!/bin/bash

# Compliance & Rules Agent Setup Script

echo "🚀 Setting up Compliance & Rules Agent..."
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "✓ Virtual environment created"
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "⚠️  IMPORTANT: Before running the application, you need to:"
echo "   1. Edit the .env file and add your Google Gemini API key"
echo "   2. Generate a secure SECRET_KEY (or use: openssl rand -hex 32)"
echo ""
echo "📝 To edit .env file, run: nano .env"
echo ""
echo "🚀 To start the application:"
echo "   1. Activate virtual environment: source venv/bin/activate"
echo "   2. Run the server: python main.py"
echo "   3. Open browser: http://localhost:8000"
echo ""
echo "📚 Default login credentials:"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo "Happy coding! 🎉"
