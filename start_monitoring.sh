#!/bin/bash

# Complete Dynamic Monitoring System
# Runs everything you need for dynamic network monitoring

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo "║     🌐 NETWORK MONITORING - DYNAMIC SYSTEM STARTUP 🌐               ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

# Change to script directory
cd "$(dirname "$0")"
PROJECT_ROOT="$(pwd)"

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -q -r requirements.txt
    echo "✅ Virtual environment created"
else
    source venv/bin/activate
    echo "✅ Virtual environment activated"
fi

echo ""
echo "📊 System Configuration:"
echo "   • Simulation Duration: 120 seconds"
echo "   • Data Update Interval: 30 seconds  "
echo "   • Dashboard Auto-refresh: 30 seconds"
echo "   • Dashboard URL: http://localhost:5000"
echo ""

# Generate initial data if needed
if [ ! -f "data/processed/flows_*.json" ] || [ ! -f "ns3_simulations/output/network-monitor-flowmon.xml" ]; then
    echo "🔄 Generating initial sample data..."
    python python_scripts/generate_sample_data.py
    
    echo "📈 Processing initial data..."
    cd python_scripts
    python data_parser.py > /dev/null 2>&1
    python metric_calculator.py > /dev/null 2>&1
    python visualizer.py > /dev/null 2>&1
    cd "$PROJECT_ROOT"
    echo "✅ Initial data ready"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Starting Services..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Create logs directory
mkdir -p logs

# Cleanup function
cleanup() {
    echo ""
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🛑 Shutting down services..."
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    if [ ! -z "$MONITOR_PID" ]; then
        echo "   Stopping dynamic monitor (PID: $MONITOR_PID)..."
        kill $MONITOR_PID 2>/dev/null
    fi
    
    if [ ! -z "$DASHBOARD_PID" ]; then
        echo "   Stopping dashboard (PID: $DASHBOARD_PID)..."
        kill $DASHBOARD_PID 2>/dev/null
    fi
    
    echo "✅ All services stopped"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    exit 0
}

# Set trap
trap cleanup SIGINT SIGTERM EXIT

# Start dynamic monitor in background
echo "🔄 Starting dynamic data monitor..."
python python_scripts/dynamic_monitor.py --interval 30 > logs/monitor.log 2>&1 &
MONITOR_PID=$!
echo "   ✅ Monitor running (PID: $MONITOR_PID)"
echo "   📝 Log file: logs/monitor.log"
echo ""

# Wait a moment
sleep 2

# Start dashboard
echo "🌐 Starting web dashboard..."
python run_dashboard.py > logs/dashboard.log 2>&1 &
DASHBOARD_PID=$!
echo "   ✅ Dashboard running (PID: $DASHBOARD_PID)"
echo "   📝 Log file: logs/dashboard.log"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ SYSTEM READY!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 Dashboard: http://localhost:5000"
echo "🔄 Data updates: Every 30 seconds"
echo "📝 Logs: logs/monitor.log and logs/dashboard.log"
echo ""
echo "Press CTRL+C to stop all services"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Wait for processes
wait
