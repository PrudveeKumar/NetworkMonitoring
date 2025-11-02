# Network Monitoring Tool - Project Documentation

## 📋 Complete Project Structure

```
NetworkMonitoring/
├── main.py                          # Main automation script
├── quickstart.sh                    # Quick setup and run script
├── requirements.txt                 # Python dependencies
├── README.md                        # Project documentation
├── .gitignore                       # Git ignore rules
│
├── ns3_simulations/                 # NS3 simulation files
│   ├── network_topology.cc          # NS3 C++ simulation code
│   ├── run_simulation.sh            # Script to run NS3 simulation
│   ├── setup_ns3.sh                 # NS3 installation script
│   └── output/                      # Simulation output files
│       ├── network-monitor-flowmon.xml
│       ├── network-monitor.tr
│       └── *.pcap
│
├── python_scripts/                  # Python analysis modules
│   ├── data_parser.py               # Parse NS3 outputs
│   ├── metric_calculator.py         # Calculate performance metrics
│   ├── visualizer.py                # Generate charts
│   ├── dashboard.py                 # Flask web application
│   └── generate_sample_data.py      # Create test data
│
├── data/                            # Data storage
│   ├── raw/                         # Raw NS3 outputs
│   └── processed/                   # Processed data & visualizations
│       ├── flows_*.json
│       ├── flows_*.csv
│       ├── metrics_*.json
│       └── *.png (visualization images)
│
├── templates/                       # HTML templates
│   └── dashboard.html               # Web dashboard template
│
└── static/                          # Web assets (CSS/JS/images)
```

## 🚀 Quick Start Guide

### Option 1: Interactive Quick Start (Recommended)
```bash
chmod +x quickstart.sh
./quickstart.sh
```

### Option 2: Manual Setup

#### Step 1: Setup Python Environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Step 2: Generate Sample Data (for testing without NS3)
```bash
python python_scripts/generate_sample_data.py
```

#### Step 3: Run Analysis Pipeline
```bash
# Using sample data
python main.py --skip-sim

# Or run full pipeline with NS3 (requires NS3 installation)
python main.py
```

#### Step 4: View Results
```bash
# Start web dashboard
python main.py --dashboard

# Open browser to http://localhost:5000
```

## 📊 Usage Examples

### Run Complete Pipeline
```bash
python main.py
```
Executes: NS3 Simulation → Data Parsing → Metric Calculation → Visualization → Dashboard

### Skip Simulation (Use Existing Data)
```bash
python main.py --skip-sim
```
Useful when you already have simulation data or using sample data.

### Parse Data Only
```bash
python main.py --parse
```
Only parse NS3 output files without running simulation.

### Generate Visualizations Only
```bash
python main.py --visualize
```
Create charts from existing processed data.

### Start Dashboard Only
```bash
python main.py --dashboard
```
Launch the web interface at http://localhost:5000

### Individual Module Usage

#### Data Parser
```bash
cd python_scripts
python data_parser.py
```

#### Metric Calculator
```bash
cd python_scripts
python metric_calculator.py
```

#### Visualizer
```bash
cd python_scripts
python visualizer.py
```

## 🔧 NS3 Installation (Required for Simulation)

### Automated Installation
```bash
cd ns3_simulations
chmod +x setup_ns3.sh
./setup_ns3.sh
```

### Manual Installation
```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y g++ python3 python3-dev pkg-config sqlite3 \
    python3-setuptools git qt5-default mercurial cmake build-essential

# Download NS3
cd ~
wget https://www.nsnam.org/releases/ns-allinone-3.38.tar.bz2
tar xjf ns-allinone-3.38.tar.bz2
cd ns-allinone-3.38/ns-3.38

# Build NS3
./ns3 configure --enable-examples
./ns3 build

# Copy simulation file
cp /path/to/NetworkMonitoring/ns3_simulations/network_topology.cc scratch/
```

## 📈 Understanding the Output

### Generated Files

1. **Flow Data** (`data/processed/flows_*.json`)
   - Individual flow statistics
   - Throughput, delay, jitter per flow
   - Source/destination addresses

2. **Metrics** (`data/processed/metrics_*.json`)
   - Aggregated network statistics
   - Performance summaries
   - Bottleneck identification

3. **Visualizations** (`data/processed/*.png`)
   - Throughput per flow
   - Delay distribution
   - Packet loss comparison
   - Jitter analysis
   - Performance comparison
   - Network health dashboard

### Key Metrics Explained

| Metric | Description | Good Range | Warning | Critical |
|--------|-------------|------------|---------|----------|
| **Throughput** | Data transfer rate | > 5 Mbps | 2-5 Mbps | < 2 Mbps |
| **Delay** | Packet transmission time | < 20 ms | 20-50 ms | > 50 ms |
| **Jitter** | Delay variation | < 10 ms | 10-20 ms | > 20 ms |
| **Packet Loss** | % of lost packets | < 2% | 2-5% | > 5% |

## 🎨 Web Dashboard Features

Access at: http://localhost:5000

### Real-time Metrics Cards
- Total active flows
- Average throughput
- Average delay
- Packet loss percentage
- Network health status

### Interactive Visualizations
- Network health dashboard
- Performance comparison charts
- Throughput analysis
- Delay distribution
- Packet loss comparison
- Jitter analysis

### Flow Details Table
- Per-flow statistics
- Color-coded status indicators
- Source/destination information

### Auto-refresh
Dashboard automatically refreshes every 30 seconds

## 🔍 Troubleshooting

### Issue: "NS3 not found"
**Solution:** 
```bash
cd ns3_simulations
./setup_ns3.sh
```
Or update `NS3_PATH` in `run_simulation.sh`

### Issue: "No flow data available"
**Solution:**
```bash
# Generate sample data for testing
python python_scripts/generate_sample_data.py

# Then run pipeline
python main.py --skip-sim
```

### Issue: "Module not found" errors
**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Dashboard doesn't show charts
**Solution:**
```bash
# Regenerate visualizations
python main.py --visualize

# Check if PNG files exist
ls -lh data/processed/*.png
```

### Issue: "Port 5000 already in use"
**Solution:**
Edit `python_scripts/dashboard.py` and change:
```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

## 🧪 Testing Without NS3

You can test the complete analysis pipeline without installing NS3:

```bash
# 1. Generate sample data
python python_scripts/generate_sample_data.py

# 2. Run analysis (skip simulation)
python main.py --skip-sim

# 3. Start dashboard
python main.py --dashboard
```

## 📚 Module Reference

### data_parser.py
- `parse_flowmonitor_xml()` - Extract flow statistics from NS3 XML
- `parse_trace_file()` - Parse ASCII trace files
- `save_to_csv()` - Export data to CSV
- `save_to_json()` - Export data to JSON

### metric_calculator.py
- `calculate_throughput_metrics()` - Throughput statistics
- `calculate_delay_metrics()` - Delay analysis
- `calculate_jitter_metrics()` - Jitter analysis
- `calculate_packet_loss_metrics()` - Loss statistics
- `identify_bottlenecks()` - Find performance issues

### visualizer.py
- `plot_throughput_per_flow()` - Bar chart
- `plot_delay_distribution()` - Histogram
- `plot_packet_loss_comparison()` - Comparison chart
- `plot_jitter_analysis()` - Box plot
- `plot_network_health_dashboard()` - Comprehensive dashboard

### dashboard.py
- Flask web server
- REST API endpoints
- Real-time data display

## 🎯 Expected Results

### Sample Output
```
=== Network Monitoring Report ===
Simulation Time: 15.0 seconds
Total Nodes: 6
Active Flows: 3

Performance Summary:
✓ Average Throughput: 7.85 Mbps
✓ Mean Delay: 14.6 ms
✓ Packet Loss Rate: 1.8%
✓ Network Utilization: 78%
```

### Network Topology
```
Client Nodes (3)     Routers (2)      Server (1)
    n0 ──┐               
    n1 ──┼── n3 ──── n4 ──── n5
    n2 ──┘               
```

## 🔬 Customization

### Modify Network Topology
Edit `ns3_simulations/network_topology.cc`:
- Change number of nodes
- Adjust bandwidth/delay
- Add/remove flows
- Modify protocols (TCP/UDP)

### Adjust Simulation Duration
```cpp
double simulationTime = 30.0;  // Change from 20 to 30 seconds
```

### Change Visualization Styles
Edit `python_scripts/visualizer.py`:
- Modify color schemes
- Adjust chart sizes
- Add new chart types

## 📖 Learning Resources

### NS3 Documentation
- Official: https://www.nsnam.org/documentation/
- Tutorials: https://www.nsnam.org/docs/tutorial/html/

### Python Libraries
- Matplotlib: https://matplotlib.org/
- Flask: https://flask.palletsprojects.com/
- Pandas: https://pandas.pydata.org/

## 🤝 Contributing

Feel free to:
- Add new network scenarios
- Implement additional metrics
- Enhance visualizations
- Improve dashboard UI
- Add machine learning for anomaly detection

## 📄 License

MIT License - Educational Project

---

**Project Type:** Network Simulation & Analysis  
**Technologies:** NS3, Python, Flask, Matplotlib  
**Purpose:** Educational demonstration of network monitoring concepts
