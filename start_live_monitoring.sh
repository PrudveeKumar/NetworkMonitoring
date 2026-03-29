#!/bin/bash

echo "=========================================="
echo "🚀 Starting Live Network Monitoring System"
echo "=========================================="
echo ""

# Get the project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

# Activate virtual environment
source venv/bin/activate

# Kill any existing processes
pkill -f "python.*continuous_monitor.py" 2>/dev/null
pkill -f "python.*dashboard.py" 2>/dev/null
sleep 2

# Start the continuous monitor in background
echo "📊 Starting continuous NS3 monitor..."
python python_scripts/continuous_monitor.py > logs/monitor.log 2>&1 &
MONITOR_PID=$!
echo "   Monitor PID: $MONITOR_PID"

# Wait a bit for first data to be generated
sleep 3

# Start the dashboard
echo "🌐 Starting live dashboard..."
python python_scripts/dashboard.py > logs/dashboard.log 2>&1 &
DASHBOARD_PID=$!
echo "   Dashboard PID: $DASHBOARD_PID"

echo ""
echo "=========================================="
echo "✅ Live Monitoring System Started!"
echo "=========================================="
echo ""
echo "📊 Continuous Monitor: Running (PID: $MONITOR_PID)"
echo "🌐 Live Dashboard: http://localhost:5000"
echo ""
echo "Monitor logs: tail -f logs/monitor.log"
echo "Dashboard logs: tail -f logs/dashboard.log"
echo ""
echo "To stop: pkill -f continuous_monitor && pkill -f dashboard"
echo "=========================================="
