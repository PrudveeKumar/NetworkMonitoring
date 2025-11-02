#!/usr/bin/env python3
"""
Continuous NS3 Simulation Runner
Runs NS3 simulations continuously and processes data in real-time
"""

import os
import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime
import signal
import threading

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from data_parser import NS3DataParser
from metric_calculator import MetricCalculator
from visualizer import NetworkVisualizer


class ContinuousSimulator:
    """Manages continuous NS3 simulations with real-time data processing"""
    
    def __init__(self, ns3_path=None, simulation_duration=30):
        self.project_root = Path(__file__).parent.parent
        self.ns3_path = ns3_path or os.path.expanduser("~/ns-allinone-3.38/ns-3.38")
        self.simulation_duration = simulation_duration
        self.running = False
        self.simulation_count = 0
        
    def check_ns3_available(self):
        """Check if NS3 is installed"""
        return Path(self.ns3_path).exists()
    
    def run_single_simulation(self):
        """Run a single NS3 simulation"""
        try:
            if not self.check_ns3_available():
                print("⚠️  NS3 not found, using sample data generator")
                return self.generate_sample_data()
            
            print(f"  🚀 Starting NS3 simulation #{self.simulation_count + 1}...")
            
            # Copy simulation file if needed
            sim_file = self.project_root / 'ns3_simulations' / 'network_topology.cc'
            ns3_scratch = Path(self.ns3_path) / 'scratch' / 'network_topology.cc'
            
            if sim_file.exists() and not ns3_scratch.exists():
                import shutil
                shutil.copy(sim_file, ns3_scratch)
            
            # Run simulation
            cmd = [
                './ns3', 'run',
                f'scratch/network_topology --simulationTime={self.simulation_duration}'
            ]
            
            result = subprocess.run(
                cmd,
                cwd=self.ns3_path,
                capture_output=True,
                text=True,
                timeout=self.simulation_duration + 30
            )
            
            if result.returncode == 0:
                # Move output files to project directory
                self.move_output_files()
                return True
            else:
                print(f"  ❌ Simulation failed: {result.stderr[:200]}")
                return False
                
        except subprocess.TimeoutExpired:
            print("  ⏱️  Simulation timeout")
            return False
        except Exception as e:
            print(f"  ❌ Simulation error: {e}")
            return False
    
    def generate_sample_data(self):
        """Generate sample data when NS3 is not available"""
        try:
            import random
            import xml.etree.ElementTree as ET
            
            output_dir = self.project_root / 'ns3_simulations' / 'output'
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate varying data
            root = ET.Element("FlowMonitor")
            classifier = ET.SubElement(root, "Ipv4FlowClassifier")
            
            flow_configs = [
                {"src": "10.1.1.1", "dst": "10.1.5.2", "proto": "17", "sport": "49153", "dport": "9"},
                {"src": "10.1.2.1", "dst": "10.1.5.2", "proto": "17", "sport": "49154", "dport": "9"},
                {"src": "10.1.3.1", "dst": "10.1.5.2", "proto": "6", "sport": "49155", "dport": "50000"},
            ]
            
            for i, config in enumerate(flow_configs, 1):
                ET.SubElement(classifier, "Flow", 
                    flowId=str(i),
                    sourceAddress=config["src"],
                    destinationAddress=config["dst"],
                    protocol=config["proto"],
                    sourcePort=config["sport"],
                    destinationPort=config["dport"])
            
            flow_stats = ET.SubElement(root, "FlowStats")
            base_time = 2000000000 + (self.simulation_count * 10000000000)
            
            for i in range(1, 4):
                # Realistic varying performance
                congestion = 1.0 + random.uniform(-0.3, 0.3)
                tx_packets = int(random.uniform(500, 2000) * congestion)
                rx_packets = int(tx_packets * random.uniform(0.92, 0.99))
                
                duration = 15000000000
                avg_delay = random.uniform(5, 35) * 1000000 * congestion
                avg_jitter = random.uniform(1, 12) * 1000000
                
                ET.SubElement(flow_stats, "Flow",
                    flowId=str(i),
                    timeFirstTxPacket=f"{base_time}ns",
                    timeLastTxPacket=f"{base_time + duration}ns",
                    timeFirstRxPacket=f"{base_time + int(avg_delay)}ns",
                    timeLastRxPacket=f"{base_time + duration + int(avg_delay)}ns",
                    delaySum=f"{int(avg_delay * rx_packets)}ns",
                    jitterSum=f"{int(avg_jitter * (rx_packets - 1))}ns",
                    txBytes=str(tx_packets * 1024),
                    rxBytes=str(rx_packets * 1024),
                    txPackets=str(tx_packets),
                    rxPackets=str(rx_packets),
                    lostPackets=str(tx_packets - rx_packets))
            
            tree = ET.ElementTree(root)
            ET.indent(tree, space="  ")
            xml_path = output_dir / 'network-monitor-flowmon.xml'
            tree.write(xml_path, encoding="utf-8", xml_declaration=True)
            
            return True
            
        except Exception as e:
            print(f"  ❌ Sample data generation failed: {e}")
            return False
    
    def move_output_files(self):
        """Move NS3 output files to project directory"""
        try:
            ns3_output = Path(self.ns3_path)
            project_output = self.project_root / 'ns3_simulations' / 'output'
            project_output.mkdir(parents=True, exist_ok=True)
            
            for pattern in ['network-monitor-flowmon.xml', 'network-monitor.tr', 'network-monitor-*.pcap']:
                for file in ns3_output.glob(pattern):
                    dest = project_output / file.name
                    file.rename(dest)
                    
        except Exception as e:
            print(f"  ⚠️  Could not move files: {e}")
    
    def process_simulation_data(self):
        """Process simulation data through the complete pipeline"""
        try:
            # Parse data
            parser = NS3DataParser(
                output_dir=str(self.project_root / 'ns3_simulations' / 'output'),
                data_dir=str(self.project_root / 'data')
            )
            
            flows = parser.parse_flowmonitor_xml()
            if not flows:
                return False
            
            parser.save_to_json()
            
            # Calculate metrics
            calculator = MetricCalculator(
                data_dir=str(self.project_root / 'data' / 'processed')
            )
            
            if not calculator.load_flow_data():
                return False
            
            calculator.calculate_all_metrics()
            calculator.save_metrics()
            
            # Generate visualizations (in background thread to not block)
            viz_thread = threading.Thread(target=self.generate_visualizations)
            viz_thread.daemon = True
            viz_thread.start()
            
            return True
            
        except Exception as e:
            print(f"  ❌ Data processing error: {e}")
            return False
    
    def generate_visualizations(self):
        """Generate visualizations in background"""
        try:
            visualizer = NetworkVisualizer(
                data_dir=str(self.project_root / 'data' / 'processed'),
                output_dir=str(self.project_root / 'data' / 'processed')
            )
            
            if visualizer.load_data():
                visualizer.generate_all_visualizations()
                
        except Exception as e:
            print(f"  ⚠️  Visualization error: {e}")
    
    def run_continuous(self, interval=45):
        """Run simulations continuously"""
        self.running = True
        
        print("\n" + "=" * 70)
        print("CONTINUOUS NETWORK SIMULATION - LIVE MONITORING")
        print("=" * 70)
        print(f"\nSimulation Duration: {self.simulation_duration} seconds")
        print(f"Update Interval: {interval} seconds")
        print(f"NS3 Available: {'Yes' if self.check_ns3_available() else 'No (using sample data)'}")
        print("\nPress CTRL+C to stop\n")
        print("=" * 70 + "\n")
        
        while self.running:
            try:
                self.simulation_count += 1
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                print(f"\n[{timestamp}] 🔄 Simulation Cycle #{self.simulation_count}")
                print("-" * 70)
                
                # Run simulation
                sim_success = self.run_single_simulation()
                
                if sim_success:
                    print("  ✅ Simulation completed")
                    
                    # Process data
                    print("  📊 Processing data...")
                    process_success = self.process_simulation_data()
                    
                    if process_success:
                        print("  ✅ Data updated - Dashboard will refresh automatically")
                    else:
                        print("  ⚠️  Data processing incomplete")
                else:
                    print("  ⚠️  Simulation failed, will retry")
                
                print(f"  ⏰ Next update in {interval} seconds...")
                print("-" * 70)
                
                # Wait before next cycle
                time.sleep(interval)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"  ❌ Cycle error: {e}")
                time.sleep(5)  # Short wait before retry
        
        print("\n" + "=" * 70)
        print(f"Continuous simulation stopped. Total cycles: {self.simulation_count}")
        print("=" * 70 + "\n")
    
    def stop(self):
        """Stop continuous simulation"""
        self.running = False


def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print("\n\n🛑 Shutdown signal received...")
    sys.exit(0)


def main():
    """Main entry point"""
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Parse arguments
    sim_duration = 30  # seconds per simulation
    interval = 45  # seconds between simulations
    
    if len(sys.argv) > 1:
        try:
            sim_duration = int(sys.argv[1])
        except:
            pass
    
    if len(sys.argv) > 2:
        try:
            interval = int(sys.argv[2])
        except:
            pass
    
    # Create and run simulator
    simulator = ContinuousSimulator(simulation_duration=sim_duration)
    simulator.run_continuous(interval=interval)


if __name__ == '__main__':
    main()
