#!/bin/bash

# Setup script for ETL Pipeline
# This script automates the installation process

echo "=================================================="
echo "ETL Pipeline for RAG - Setup Script"
echo "=================================================="
echo ""

# Check Python version
echo "1. Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Error: Python 3 is not installed!"
    echo "Please install Python 3.8 or higher"
    exit 1
fi
echo "✅ Python found"
echo ""

# Create virtual environment
echo "2. Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "3. Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "4. Upgrading pip..."
pip install --upgrade pip --quiet
echo "✅ pip upgraded"
echo ""

# Install dependencies
echo "5. Installing dependencies..."
echo "   This may take a few minutes..."
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo "❌ Error installing dependencies"
    echo "Trying without --quiet flag for debugging..."
    pip install -r requirements.txt
    exit 1
fi
echo "✅ Dependencies installed"
echo ""

# Create directory structure
echo "6. Creating directory structure..."
mkdir -p data/input
mkdir -p data/output
mkdir -p data/temp
echo "✅ Directories created"
echo ""

# Generate sample data
echo "7. Generating sample data..."
python create_samples.py
echo "✅ Sample data created"
echo ""

# Run test
echo "8. Running pipeline test..."
python main.py --input data/input/samples --output test_run
if [ $? -ne 0 ]; then
    echo "❌ Test run failed"
    exit 1
fi
echo "✅ Test completed successfully"
echo ""

echo "=================================================="
echo "✅ Setup completed successfully!"
echo "=================================================="
echo ""
echo "Quick Start Commands:"
echo "  1. Activate environment:  source venv/bin/activate"
echo "  2. Run pipeline:          python main.py"
echo "  3. See examples:          python examples.py"
echo "  4. Read docs:             cat README.md"
echo ""
echo "Your processed data is in: data/output/"
echo "=================================================="
