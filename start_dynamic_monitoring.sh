#!/bin/bash

# Dynamic Monitoring Startup Script
# Starts both the dashboard and dynamic data updater

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo "║           🌐 DYNAMIC NETWORK MONITORING SYSTEM 🌐                   ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

echo "📊 Starting Dynamic Network Monitoring..."
echo ""
echo "This will:"
echo "  1. Start the web dashboard on http://localhost:5000"
echo "  2. Begin dynamic data updates every 15 seconds"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Generate initial data
echo "🔄 Generating initial data..."
python python_scripts/generate_sample_data.py

# Process initial data
echo "📈 Processing initial data..."
cd python_scripts
python data_parser.py
python metric_calculator.py
python visualizer.py
cd ..

echo ""
echo "✅ Initial setup complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🚀 Starting services..."
echo ""
echo "  📊 Dashboard: http://localhost:5000"
echo "  🔄 Data updates: Every 15 seconds"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Press CTRL+C to stop all services"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🛑 Stopping all services..."
    kill $UPDATER_PID 2>/dev/null
    kill $DASHBOARD_PID 2>/dev/null
    echo "✅ Services stopped"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    exit 0
}

# Set trap for cleanup
trap cleanup SIGINT SIGTERM

# Start dynamic updater in background
python python_scripts/dynamic_updater.py &
UPDATER_PID=$!
echo "✅ Dynamic updater started (PID: $UPDATER_PID)"

# Wait a moment for updater to initialize
sleep 2

# Start dashboard
echo "✅ Starting dashboard..."
echo ""
python python_scripts/dashboard.py &
DASHBOARD_PID=$!

# Wait for both processes
wait
