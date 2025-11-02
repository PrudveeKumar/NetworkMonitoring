#!/bin/bash

# Quick Start Script for Network Monitoring Tool
# This script sets up the environment and runs the complete pipeline

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║          Network Monitoring Tool - Quick Start                 ║"
echo "║                NS3 + Python Analysis System                    ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

# Make scripts executable
chmod +x ns3_simulations/*.sh
chmod +x main.py

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Setup complete! Choose an option:"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "1. Run full pipeline (NS3 simulation + analysis + dashboard)"
echo "2. Skip simulation and use existing data"
echo "3. Generate visualizations only"
echo "4. Start web dashboard only"
echo "5. Install NS3 (required for simulation)"
echo "6. Exit"
echo ""
read -p "Enter choice (1-6): " choice

case $choice in
    1)
        echo ""
        echo "Running full pipeline..."
        python3 main.py
        ;;
    2)
        echo ""
        echo "Using existing data..."
        python3 main.py --skip-sim
        ;;
    3)
        echo ""
        echo "Generating visualizations..."
        python3 main.py --visualize
        ;;
    4)
        echo ""
        echo "Starting web dashboard..."
        python3 main.py --dashboard
        ;;
    5)
        echo ""
        echo "Starting NS3 installation..."
        cd ns3_simulations
        chmod +x setup_ns3.sh
        ./setup_ns3.sh
        ;;
    6)
        echo "Exiting..."
        exit 0
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac
