#!/usr/bin/env python3
"""
Continuous NS3 Network Monitor
Runs simulations continuously and updates data in real-time
"""

import os
import sys
import time
import signal
import subprocess
from pathlib import Path
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
SCRIPT_DIR = PROJECT_ROOT / 'python_scripts'
sys.path.insert(0, str(PROJECT_ROOT))

from python_scripts.data_parser import NS3DataParser
from python_scripts.metric_calculator import MetricCalculator
from python_scripts.visualizer import NetworkVisualizer

# Paths - using absolute paths
NS3_DIR = PROJECT_ROOT / 'ns3_simulations'
OUTPUT_DIR = NS3_DIR / 'output'
DATA_DIR = PROJECT_ROOT / 'data' / 'processed'
STATIC_DIR = PROJECT_ROOT / 'static'

# Create directories if they don't exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
STATIC_DIR.mkdir(parents=True, exist_ok=True)

running = True

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    global running
    print("\n\n🛑 Stopping continuous monitoring...")
    running = False
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def run_simulation():
    """Run a single NS3 simulation"""
    print(f"\n{'='*60}")
    print(f"🚀 Starting NS3 Simulation - {datetime.now().strftime('%H:%M:%S')}")
    print(f"{'='*60}\n")
    
    try:
        # Generate sample data (replace with actual NS3 simulation when ready)
        result = subprocess.run(
            [sys.executable, str(SCRIPT_DIR / 'generate_sample_data.py')],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            print(f"⚠️  Simulation warning: {result.stderr}")
            return False
        
        print("✅ Simulation completed successfully")
        return True
        
    except subprocess.TimeoutExpired:
        print("⚠️  Simulation timed out")
        return False
    except Exception as e:
        print(f"❌ Simulation error: {e}")
        return False

def process_data():
    """Process simulation data through the pipeline"""
    try:
        # Parse data using absolute paths
        parser = NS3DataParser(
            output_dir=str(OUTPUT_DIR),
            data_dir=str(DATA_DIR.parent)
        )
        
        # Use absolute path for XML file
        xml_file = OUTPUT_DIR / 'network-monitor-flowmon.xml'
        if not xml_file.exists():
            print(f"⚠️  XML file not found: {xml_file}")
            return False
            
        flows = parser.parse_flowmonitor_xml(xml_file=str(xml_file))
        
        if not flows:
            print("⚠️  No flow data parsed")
            return False
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        flows_file = DATA_DIR / f'flows_{timestamp}.json'
        parser.save_to_json(output_file=str(flows_file))
        print(f"✅ Parsed {len(flows)} flows")
        
        # Calculate metrics
        calculator = MetricCalculator(data_dir=str(DATA_DIR))
        calculator.flows = flows
        calculator.calculate_all_metrics()
        metrics = calculator.metrics
        metrics['timestamp'] = datetime.now().isoformat()
        
        # Save metrics
        import json
        metrics_file = DATA_DIR / f'metrics_{timestamp}.json'
        with open(metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        avg_throughput = metrics.get('throughput', {}).get('average', 0)
        print(f"✅ Calculated metrics - Throughput: {avg_throughput:.2f} Mbps")
        
        # Generate visualizations
        viz = NetworkVisualizer(data_dir=str(DATA_DIR), output_dir=str(STATIC_DIR))
        viz.flows = flows
        viz.metrics = metrics
        viz.plot_throughput_per_flow()
        viz.plot_delay_distribution()
        viz.plot_packet_loss_comparison()
        viz.plot_jitter_analysis()
        viz.plot_network_health_dashboard()
        
        print("✅ Generated visualizations")
        
        # Save latest timestamp for dashboard
        latest_file = PROJECT_ROOT / 'data' / 'processed' / 'latest.json'
        with open(latest_file, 'w') as f:
            json.dump({
                'timestamp': timestamp,
                'update_time': datetime.now().isoformat()
            }, f)
        
        return True
        
    except Exception as e:
        print(f"❌ Processing error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main continuous monitoring loop"""
    print("\n" + "="*60)
    print("🌐 CONTINUOUS NETWORK MONITORING SYSTEM")
    print("="*60)
    print("\n📊 Starting continuous NS3 simulation and monitoring...")
    print("🔄 Simulations will run every 10 seconds")
    print("💡 Press CTRL+C to stop\n")
    print("="*60 + "\n")
    
    cycle = 0
    
    while running:
        cycle += 1
        print(f"\n🔄 Cycle #{cycle}")
        
        # Run simulation
        if run_simulation():
            # Process the data
            process_data()
        
        if running:
            print(f"\n⏳ Waiting 10 seconds before next cycle...")
            print(f"{'─'*60}\n")
            time.sleep(10)

if __name__ == '__main__':
    main()
