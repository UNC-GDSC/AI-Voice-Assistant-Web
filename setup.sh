#!/bin/bash

# AI Voice Assistant Setup Script
# This script sets up the development environment

set -e

echo "🚀 Setting up AI Voice Assistant..."

# Check Python version
echo "📌 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.8 or higher is required. Found: $python_version"
    exit 1
fi
echo "✅ Python $python_version detected"

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "ℹ️  Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your API keys!"
else
    echo "ℹ️  .env file already exists"
fi

# Create logs directory
echo "📁 Creating logs directory..."
mkdir -p logs

# Summary
echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Edit .env file and add your API keys:"
echo "      - For OpenAI: Add OPENAI_API_KEY"
echo "      - For Anthropic: Add ANTHROPIC_API_KEY"
echo ""
echo "   2. Activate the virtual environment:"
echo "      source venv/bin/activate"
echo ""
echo "   3. Run the application:"
echo "      python app.py"
echo ""
echo "   4. Open your browser to:"
echo "      http://localhost:5000"
echo ""
echo "🐳 For Docker deployment:"
echo "   docker-compose up -d"
echo ""
