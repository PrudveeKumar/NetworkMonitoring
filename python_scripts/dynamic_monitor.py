#!/usr/bin/env python3
"""
Dynamic Network Monitor
Runs simulations periodically and updates data in real-time
"""

import sys
import time
import subprocess
import threading
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from python_scripts.data_parser import NS3DataParser
from python_scripts.metric_calculator import MetricCalculator
from python_scripts.visualizer import NetworkVisualizer


class DynamicMonitor:
    """Runs continuous network monitoring with periodic updates"""
    
    def __init__(self, update_interval=60):
        """
        Initialize dynamic monitor
        
        Args:
            update_interval: Seconds between simulation runs (default: 60)
        """
        self.project_root = Path(__file__).parent.parent
        self.update_interval = update_interval
        self.running = False
        self.iteration = 0
    
    def run_analysis_cycle(self):
        """Run one complete analysis cycle"""
        self.iteration += 1
        
        print(f"\n{'='*70}")
        print(f"  Monitoring Cycle #{self.iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}\n")
        
        try:
            # Step 1: Parse simulation data
            print("📊 Parsing simulation data...")
            parser = NS3DataParser(
                output_dir=str(self.project_root / 'ns3_simulations' / 'output'),
                data_dir=str(self.project_root / 'data')
            )
            
            flows = parser.parse_flowmonitor_xml()
            if not flows:
                print("⚠️  No flow data found. Skipping this cycle.")
                return False
            
            parser.parse_trace_file()
            parser.save_to_csv()
            parser.save_to_json()
            print("✅ Data parsing complete")
            
            # Step 2: Calculate metrics
            print("\n📈 Calculating metrics...")
            calculator = MetricCalculator(
                data_dir=str(self.project_root / 'data' / 'processed')
            )
            
            if calculator.load_flow_data():
                calculator.calculate_all_metrics()
                calculator.save_metrics()
                print("✅ Metrics calculation complete")
            
            # Step 3: Generate visualizations
            print("\n📊 Generating visualizations...")
            visualizer = NetworkVisualizer(
                data_dir=str(self.project_root / 'data' / 'processed'),
                output_dir=str(self.project_root / 'data' / 'processed')
            )
            
            if visualizer.load_data():
                visualizer.generate_all_visualizations()
                print("✅ Visualizations complete")
            
            print(f"\n{'='*70}")
            print(f"  Cycle #{self.iteration} complete!")
            print(f"{'='*70}\n")
            
            return True
            
        except Exception as e:
            print(f"❌ Error in analysis cycle: {e}")
            return False
    
    def start_monitoring(self):
        """Start continuous monitoring"""
        self.running = True
        
        print("\n╔══════════════════════════════════════════════════════════════════════╗")
        print("║              🌐 Dynamic Network Monitoring Started 🌐               ║")
        print("╚══════════════════════════════════════════════════════════════════════╝\n")
        print(f"Update interval: {self.update_interval} seconds")
        print("Press Ctrl+C to stop monitoring\n")
        
        try:
            while self.running:
                # Run analysis cycle
                success = self.run_analysis_cycle()
                
                if success:
                    print(f"💤 Waiting {self.update_interval} seconds until next cycle...")
                    print(f"   (Press Ctrl+C to stop)\n")
                else:
                    print(f"⚠️  Cycle failed. Retrying in {self.update_interval} seconds...\n")
                
                # Wait for next cycle
                time.sleep(self.update_interval)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Monitoring stopped by user")
            self.running = False
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.running = False


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Dynamic Network Monitor')
    parser.add_argument('--interval', type=int, default=60,
                       help='Update interval in seconds (default: 60)')
    parser.add_argument('--once', action='store_true',
                       help='Run once and exit (no continuous monitoring)')
    
    args = parser.parse_args()
    
    monitor = DynamicMonitor(update_interval=args.interval)
    
    if args.once:
        # Run once and exit
        print("Running single analysis cycle...")
        monitor.run_analysis_cycle()
    else:
        # Continuous monitoring
        monitor.start_monitoring()


if __name__ == '__main__':
    main()
