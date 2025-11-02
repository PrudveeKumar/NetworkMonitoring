# 🌐 Network Monitoring and Analysis Tool

A comprehensive network performance monitoring system using NS3 simulation and Python-based analysis.

## 🎯 Project Overview

This tool simulates virtual network environments using NS3 (Network Simulator 3) and provides automated monitoring, analysis, and visualization of key performance metrics including:

- **Throughput**: Data transfer rate over time
- **Latency/Delay**: Packet transmission time
- **Packet Loss**: Percentage of dropped packets
- **Jitter**: Variation in packet delay

## 🛠️ Technology Stack

- **NS3**: Network simulation engine (C++)
- **Python 3.8+**: Data processing and automation
- **Flask**: Web dashboard backend
- **Matplotlib/Plotly**: Data visualization
- **Ubuntu/Linux**: Recommended OS environment

## 📁 Project Structure

```
NetworkMonitoring/
├── ns3_simulations/           # NS3 simulation files
│   ├── network_topology.cc    # Main simulation script
│   ├── run_simulation.sh      # Simulation executor
│   └── output/                # Simulation outputs
├── python_scripts/            # Python analysis modules
│   ├── data_parser.py         # NS3 output parser
│   ├── metric_calculator.py   # Performance metrics
│   ├── visualizer.py          # Graph generator
│   └── dashboard.py           # Flask web app
├── data/                      # Data storage
│   ├── raw/                   # NS3 raw outputs
│   └── processed/             # Processed metrics
├── static/                    # Web assets (CSS/JS)
├── templates/                 # HTML templates
├── main.py                    # Main automation script
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Installation Guide

### Step 1: Install NS3

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y g++ python3 python3-dev pkg-config sqlite3 \
    python3-setuptools git qt5-default mercurial gir1.2-goocanvas-2.0 \
    python3-gi python3-gi-cairo python3-pygraphviz gir1.2-gtk-3.0 \
    ipython3 tcpdump wireshark libxml2 libxml2-dev cmake

# Download NS3 (version 3.38 or later)
cd ~
wget https://www.nsnam.org/releases/ns-allinone-3.38.tar.bz2
tar xjf ns-allinone-3.38.tar.bz2
cd ns-allinone-3.38/ns-3.38

# Configure and build NS3
./ns3 configure --enable-examples --enable-tests
./ns3 build
```

### Step 2: Setup Python Environment

```bash
# Navigate to project directory
cd /home/prudvee-kumar-y/projects/NetworkMonitoring

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### Step 3: Link NS3 Simulation

```bash
# Copy the simulation file to NS3 scratch directory
# (Update the NS3 path according to your installation)
cp ns3_simulations/network_topology.cc ~/ns-allinone-3.38/ns-3.38/scratch/
```

## 📊 Usage

### Option 1: Run Full Automation

```bash
# Activate virtual environment
source venv/bin/activate

# Run complete pipeline
python main.py
```

### Option 2: Manual Execution

```bash
# Step 1: Run NS3 simulation
cd ns3_simulations
./run_simulation.sh

# Step 2: Process data
cd ../python_scripts
python data_parser.py
python metric_calculator.py

# Step 3: Generate visualizations
python visualizer.py

# Step 4: Launch web dashboard
python dashboard.py
# Open browser at http://localhost:5000
```

## 📈 Output Examples

### Performance Metrics

```
=== Network Monitoring Report ===
Simulation Time: 15.0 seconds
Total Nodes: 6
Active Flows: 4

Performance Summary:
✓ Average Throughput: 8.42 Mbps
✓ Mean Delay: 12.3 ms
✓ Packet Loss Rate: 1.2%
✓ Network Utilization: 84%
```

### Generated Visualizations

1. **Throughput vs Time** - Line graph showing data rate over simulation period
2. **Latency Distribution** - Histogram of packet delays
3. **Packet Loss Per Flow** - Bar chart comparing flow performance
4. **Network Health Dashboard** - Real-time web interface

## 🎛️ Configuration

Edit `ns3_simulations/network_topology.cc` to modify:
- Number of nodes
- Network topology (point-to-point, star, mesh)
- Bandwidth and delay parameters
- Traffic patterns (TCP/UDP)
- Simulation duration

## 🔍 Troubleshooting

**Issue**: NS3 simulation fails to run
- **Solution**: Verify NS3 installation with `./ns3 run hello-simulator`

**Issue**: Python can't parse XML files
- **Solution**: Install lxml: `pip install lxml`

**Issue**: Dashboard doesn't display graphs
- **Solution**: Check if data files exist in `data/processed/`

## 📚 Learning Outcomes

- Understanding network simulation principles
- NS3 framework usage and scripting
- Performance metric analysis
- Data visualization techniques
- Real-time monitoring dashboard development

## 🤝 Contributing

This is an educational project. Feel free to:
- Add new network scenarios
- Implement additional metrics (bandwidth utilization, RTT)
- Enhance visualizations
- Add machine learning for anomaly detection

## 📄 License

MIT License - Educational Project

## 👨‍💻 Author

Network Monitoring Tool - NS3 & Python Integration Project

---

**Last Updated**: October 2025
