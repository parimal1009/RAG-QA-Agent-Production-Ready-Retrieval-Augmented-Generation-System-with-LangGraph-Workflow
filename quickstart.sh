#!/bin/bash

# RAG Q&A Agent - Quick Start Script

echo "================================"
echo "RAG Q&A Agent - Quick Start"
echo "================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "✓ Python 3 found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check for .env file
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your GROQ_API_KEY"
    echo ""
    read -p "Press Enter after you've added your API key..."
fi

# Load documents
echo ""
echo "Loading documents into vector store..."
python main.py --mode load

# Success message
echo ""
echo "================================"
echo "✓ Setup complete!"
echo "================================"
echo ""
echo "To start using the agent:"
echo ""
echo "1. Interactive mode:"
echo "   python main.py --mode interactive"
echo ""
echo "2. Web UI:"
echo "   python main.py --mode ui"
echo ""
echo "3. Run evaluation:"
echo "   python evaluate.py"
echo ""
