#!/bin/bash

# NS3 Network Simulation Runner Script
# This script runs the NS3 simulation and organizes output files

echo "=================================="
echo "Network Monitoring Simulation"
echo "=================================="

# Configuration
NS3_PATH="$HOME/ns-allinone-3.38/ns-3.38"
SIMULATION_NAME="network_topology"
OUTPUT_DIR="$(pwd)/output"

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Check if NS3 is installed
if [ ! -d "$NS3_PATH" ]; then
    echo "ERROR: NS3 not found at $NS3_PATH"
    echo "Please update NS3_PATH in this script or install NS3"
    exit 1
fi

# Copy simulation file to NS3 scratch directory if needed
if [ -f "$SIMULATION_NAME.cc" ]; then
    echo "Copying simulation file to NS3 scratch directory..."
    cp "$SIMULATION_NAME.cc" "$NS3_PATH/scratch/"
fi

# Navigate to NS3 directory
cd "$NS3_PATH" || exit 1

echo "Building NS3..."
./ns3 build

if [ $? -ne 0 ]; then
    echo "ERROR: NS3 build failed"
    exit 1
fi

echo ""
echo "Running simulation..."
echo "===================="

# Run the simulation
./ns3 run "scratch/$SIMULATION_NAME"

if [ $? -ne 0 ]; then
    echo "ERROR: Simulation failed"
    exit 1
fi

echo ""
echo "Moving output files to project directory..."

# Move generated files to output directory
mv -f network-monitor-flowmon.xml "$OUTPUT_DIR/" 2>/dev/null
mv -f network-monitor.tr "$OUTPUT_DIR/" 2>/dev/null
mv -f network-monitor-*.pcap "$OUTPUT_DIR/" 2>/dev/null

echo ""
echo "=================================="
echo "Simulation Complete!"
echo "=================================="
echo "Output files saved to: $OUTPUT_DIR"
echo ""
ls -lh "$OUTPUT_DIR"
echo ""
