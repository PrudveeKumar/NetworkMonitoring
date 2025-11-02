#!/bin/bash

# NETWORK MONITORING TOOL - COMMAND REFERENCE
# Quick reference for all available commands

cat << 'EOF'

╔═══════════════════════════════════════════════════════════════════╗
║                NETWORK MONITORING TOOL                            ║
║                   COMMAND REFERENCE                               ║
╚═══════════════════════════════════════════════════════════════════╝

📋 SETUP COMMANDS
══════════════════════════════════════════════════════════════════

1. Interactive Setup (Recommended)
   ./quickstart.sh

2. Manual Setup
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

3. Install NS3
   cd ns3_simulations
   ./setup_ns3.sh


🚀 EXECUTION COMMANDS
══════════════════════════════════════════════════════════════════

Full Pipeline:
  python main.py                    # Complete pipeline with NS3
  python main.py --skip-sim         # Skip simulation, use existing data

Individual Components:
  python main.py --parse            # Parse data only
  python main.py --visualize        # Generate visualizations only
  python main.py --dashboard        # Start web dashboard only

Module-Specific:
  cd python_scripts
  python data_parser.py             # Run parser
  python metric_calculator.py       # Calculate metrics
  python visualizer.py              # Generate charts
  python dashboard.py               # Start web server


🧪 TESTING COMMANDS
══════════════════════════════════════════════════════════════════

Generate Sample Data:
  python python_scripts/generate_sample_data.py

Test Without NS3:
  python python_scripts/generate_sample_data.py
  python main.py --skip-sim


📊 VIEW RESULTS
══════════════════════════════════════════════════════════════════

View Generated Files:
  ls -lh data/processed/            # List all outputs
  ls -lh data/processed/*.png       # List visualizations
  cat data/processed/metrics_*.json # View metrics

Open Dashboard:
  python main.py --dashboard
  # Then open: http://localhost:5000


🔧 NS3 COMMANDS
══════════════════════════════════════════════════════════════════

Run NS3 Simulation:
  cd ns3_simulations
  ./run_simulation.sh

Manual NS3 Run:
  cd ~/ns-allinone-3.38/ns-3.38
  ./ns3 run "scratch/network_topology"

Copy Simulation to NS3:
  cp ns3_simulations/network_topology.cc ~/ns-allinone-3.38/ns-3.38/scratch/


📁 FILE LOCATIONS
══════════════════════════════════════════════════════════════════

Source Code:
  main.py                           # Main automation
  python_scripts/*.py               # Python modules
  ns3_simulations/network_topology.cc   # NS3 simulation

Data:
  data/processed/flows_*.json       # Flow data
  data/processed/metrics_*.json     # Metrics
  data/processed/*.png              # Charts

NS3 Output:
  ns3_simulations/output/*.xml      # FlowMonitor data
  ns3_simulations/output/*.tr       # Trace files
  ns3_simulations/output/*.pcap     # Packet captures


🛠️ UTILITY COMMANDS
══════════════════════════════════════════════════════════════════

Activate Virtual Environment:
  source venv/bin/activate

Deactivate Virtual Environment:
  deactivate

Update Dependencies:
  pip install -U -r requirements.txt

Make Scripts Executable:
  chmod +x main.py quickstart.sh ns3_simulations/*.sh

Clean Generated Files:
  rm -rf data/processed/*
  rm -rf ns3_simulations/output/*


📚 DOCUMENTATION
══════════════════════════════════════════════════════════════════

Read Documentation:
  cat README.md                     # Quick start
  cat DOCUMENTATION.md              # Detailed guide
  cat IMPLEMENTATION_SUMMARY.md     # Implementation details
  cat PROJECT_OVERVIEW.txt          # Project overview

View Help:
  python main.py --help


🔍 TROUBLESHOOTING
══════════════════════════════════════════════════════════════════

Check Python Version:
  python3 --version

Check Installed Packages:
  pip list

Verify NS3 Installation:
  ls ~/ns-allinone-3.38/ns-3.38

Test NS3:
  cd ~/ns-allinone-3.38/ns-3.38
  ./ns3 run hello-simulator

Check Virtual Environment:
  which python
  which pip


🌐 WEB DASHBOARD
══════════════════════════════════════════════════════════════════

Start Dashboard:
  python main.py --dashboard

Access Dashboard:
  http://localhost:5000

API Endpoints:
  http://localhost:5000/api/flows        # Flow data
  http://localhost:5000/api/metrics      # Metrics data
  http://localhost:5000/api/summary      # Summary stats
  http://localhost:5000/health           # Health check


⚙️ CUSTOMIZATION
══════════════════════════════════════════════════════════════════

Modify Network Topology:
  Edit: ns3_simulations/network_topology.cc
  # Change nodes, bandwidth, delay, protocols

Adjust Simulation Duration:
  Edit: network_topology.cc
  # Change: double simulationTime = 20.0;

Change Dashboard Port:
  Edit: python_scripts/dashboard.py
  # Change: app.run(port=5000) to desired port

Customize Visualizations:
  Edit: python_scripts/visualizer.py
  # Modify colors, chart types, sizes


📦 EXPORT COMMANDS
══════════════════════════════════════════════════════════════════

Export Flow Data:
  # Already saved as CSV and JSON in data/processed/

Copy Visualizations:
  cp data/processed/*.png ~/Desktop/

Create Archive:
  tar -czf network_monitoring_results.tar.gz data/processed/


🔄 WORKFLOW EXAMPLES
══════════════════════════════════════════════════════════════════

Example 1: Quick Test (No NS3)
  ./quickstart.sh
  # Choose option 2

Example 2: Full Pipeline
  source venv/bin/activate
  python main.py

Example 3: Regenerate Charts Only
  source venv/bin/activate
  python main.py --visualize

Example 4: View Dashboard Only
  source venv/bin/activate
  python main.py --dashboard


💡 TIPS & TRICKS
══════════════════════════════════════════════════════════════════

• Always activate virtual environment before running Python scripts
• Use --skip-sim flag when testing without NS3
• Dashboard auto-refreshes every 30 seconds
• Check DOCUMENTATION.md for detailed troubleshooting
• Sample data generator is perfect for initial testing
• All scripts support --help flag for more info


🎯 COMMON WORKFLOWS
══════════════════════════════════════════════════════════════════

First Time Setup:
  1. ./quickstart.sh
  2. Choose option 5 (Install NS3) - OPTIONAL
  3. Choose option 1 or 2 to run

Daily Use:
  1. source venv/bin/activate
  2. python main.py --skip-sim
  3. python main.py --dashboard

Development:
  1. Modify network_topology.cc
  2. python main.py
  3. Check results in data/processed/


═══════════════════════════════════════════════════════════════════

For detailed information, see:
  • README.md
  • DOCUMENTATION.md
  • IMPLEMENTATION_SUMMARY.md

═══════════════════════════════════════════════════════════════════

EOF
