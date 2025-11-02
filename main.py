#!/usr/bin/env python3
"""
Network Monitoring Tool - Main Automation Script
Orchestrates the complete pipeline: Simulation → Data Processing → Visualization → Dashboard
"""

import os
import sys
import subprocess
import time
from pathlib import Path
from datetime import datetime

# Add python_scripts to path
sys.path.insert(0, str(Path(__file__).parent / 'python_scripts'))

from data_parser import NS3DataParser
from metric_calculator import MetricCalculator
from visualizer import NetworkVisualizer


class NetworkMonitoringAutomation:
    """Main automation class for network monitoring pipeline"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.ns3_dir = self.project_root / 'ns3_simulations'
        self.data_dir = self.project_root / 'data'
        self.output_dir = self.ns3_dir / 'output'
        
    def print_header(self, title):
        """Print formatted section header"""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70 + "\n")
    
    def check_ns3_installation(self):
        """Check if NS3 is installed"""
        self.print_header("Checking NS3 Installation")
        
        ns3_path = os.path.expanduser("~/ns-allinone-3.38/ns-3.38")
        
        if os.path.exists(ns3_path):
            print(f"✓ NS3 found at: {ns3_path}")
            return True
        else:
            print(f"✗ NS3 not found at: {ns3_path}")
            print("\nTo install NS3, run:")
            print(f"  cd {self.ns3_dir}")
            print("  chmod +x setup_ns3.sh")
            print("  ./setup_ns3.sh")
            return False
    
    def run_ns3_simulation(self):
        """Run NS3 simulation"""
        self.print_header("Running NS3 Simulation")
        
        # Check if simulation script exists
        sim_script = self.ns3_dir / 'run_simulation.sh'
        
        if not sim_script.exists():
            print(f"✗ Simulation script not found: {sim_script}")
            return False
        
        # Make script executable
        os.chmod(sim_script, 0o755)
        
        print("Starting network simulation...")
        print("This may take 1-2 minutes...\n")
        
        try:
            # Run simulation
            result = subprocess.run(
                ['bash', str(sim_script)],
                cwd=str(self.ns3_dir),
                capture_output=True,
                text=True,
                timeout=300
            )
            
            print(result.stdout)
            
            if result.returncode == 0:
                print("✓ Simulation completed successfully")
                return True
            else:
                print(f"✗ Simulation failed with error:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("✗ Simulation timed out")
            return False
        except Exception as e:
            print(f"✗ Error running simulation: {e}")
            return False
    
    def parse_simulation_data(self):
        """Parse NS3 simulation output"""
        self.print_header("Parsing Simulation Data")
        
        try:
            parser = NS3DataParser(
                output_dir=str(self.output_dir),
                data_dir=str(self.data_dir)
            )
            
            flows = parser.parse_flowmonitor_xml()
            
            if not flows:
                print("✗ No flow data parsed")
                return False
            
            parser.parse_trace_file()
            parser.print_summary()
            parser.save_to_csv()
            parser.save_to_json()
            
            print("✓ Data parsing completed")
            return True
            
        except Exception as e:
            print(f"✗ Error parsing data: {e}")
            return False
    
    def calculate_metrics(self):
        """Calculate performance metrics"""
        self.print_header("Calculating Performance Metrics")
        
        try:
            calculator = MetricCalculator(
                data_dir=str(self.data_dir / 'processed')
            )
            
            if not calculator.load_flow_data():
                print("✗ Failed to load flow data")
                return False
            
            calculator.calculate_all_metrics()
            calculator.print_metrics_summary()
            calculator.save_metrics()
            
            print("✓ Metric calculation completed")
            return True
            
        except Exception as e:
            print(f"✗ Error calculating metrics: {e}")
            return False
    
    def generate_visualizations(self):
        """Generate visualization charts"""
        self.print_header("Generating Visualizations")
        
        try:
            visualizer = NetworkVisualizer(
                data_dir=str(self.data_dir / 'processed'),
                output_dir=str(self.data_dir / 'processed')
            )
            
            if not visualizer.load_data():
                print("✗ Failed to load data")
                return False
            
            charts = visualizer.generate_all_visualizations()
            
            if charts:
                print(f"✓ Generated {len(charts)} visualizations")
                return True
            else:
                print("✗ No visualizations generated")
                return False
                
        except Exception as e:
            print(f"✗ Error generating visualizations: {e}")
            return False
    
    def start_dashboard(self):
        """Start Flask dashboard"""
        self.print_header("Starting Web Dashboard")
        
        dashboard_script = self.project_root / 'python_scripts' / 'dashboard.py'
        
        if not dashboard_script.exists():
            print(f"✗ Dashboard script not found: {dashboard_script}")
            return False
        
        print("Starting Flask web server...")
        print("Dashboard URL: http://localhost:5000")
        print("\nPress CTRL+C to stop the dashboard\n")
        
        try:
            subprocess.run(
                [sys.executable, str(dashboard_script)],
                cwd=str(self.project_root / 'python_scripts')
            )
            return True
        except KeyboardInterrupt:
            print("\n\nDashboard stopped by user")
            return True
        except Exception as e:
            print(f"✗ Error starting dashboard: {e}")
            return False
    
    def run_full_pipeline(self, skip_simulation=False):
        """Run complete monitoring pipeline"""
        start_time = time.time()
        
        print("\n" + "╔" + "═" * 68 + "╗")
        print("║" + " " * 15 + "NETWORK MONITORING AUTOMATION" + " " * 24 + "║")
        print("║" + " " * 20 + "NS3 + Python Analysis" + " " * 27 + "║")
        print("╚" + "═" * 68 + "╝")
        
        # Step 1: Check NS3 (optional)
        if not skip_simulation:
            if not self.check_ns3_installation():
                print("\n⚠ Warning: NS3 not found. Skipping simulation.")
                print("Using existing simulation data if available...\n")
                time.sleep(2)
            else:
                # Step 2: Run simulation
                if not self.run_ns3_simulation():
                    print("\n✗ Pipeline failed at simulation stage")
                    return False
        else:
            print("\nSkipping NS3 simulation (using existing data)...")
        
        # Step 3: Parse data
        if not self.parse_simulation_data():
            print("\n✗ Pipeline failed at data parsing stage")
            return False
        
        # Step 4: Calculate metrics
        if not self.calculate_metrics():
            print("\n✗ Pipeline failed at metric calculation stage")
            return False
        
        # Step 5: Generate visualizations
        if not self.generate_visualizations():
            print("\n✗ Pipeline failed at visualization stage")
            return False
        
        # Pipeline completed
        elapsed_time = time.time() - start_time
        
        self.print_header("Pipeline Completed Successfully!")
        print(f"Total execution time: {elapsed_time:.2f} seconds")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\nGenerated outputs:")
        print(f"  • Processed data: {self.data_dir / 'processed'}")
        print(f"  • Visualizations: {self.data_dir / 'processed'}/*.png")
        print(f"  • Metrics: {self.data_dir / 'processed'}/metrics_*.json")
        
        print("\n" + "─" * 70)
        print("Next steps:")
        print("  1. View visualizations in: data/processed/")
        print("  2. Start dashboard: python main.py --dashboard")
        print("  3. Open browser: http://localhost:5000")
        print("─" * 70 + "\n")
        
        return True


def print_usage():
    """Print usage instructions"""
    print("""
Network Monitoring Tool - Usage

Commands:
  python main.py                    Run full pipeline (simulation + analysis)
  python main.py --skip-sim         Skip simulation, use existing data
  python main.py --parse            Parse data only
  python main.py --visualize        Generate visualizations only
  python main.py --dashboard        Start web dashboard only
  python main.py --help             Show this help message

Examples:
  # Run complete pipeline
  python main.py
  
  # Use existing simulation data
  python main.py --skip-sim
  
  # Just start the dashboard
  python main.py --dashboard
""")


def main():
    """Main entry point"""
    automation = NetworkMonitoringAutomation()
    
    # Parse command line arguments
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    if '--help' in args or '-h' in args:
        print_usage()
        return
    
    if '--dashboard' in args:
        automation.start_dashboard()
        return
    
    if '--parse' in args:
        automation.parse_simulation_data()
        return
    
    if '--visualize' in args:
        automation.generate_visualizations()
        return
    
    # Run full pipeline
    skip_sim = '--skip-sim' in args or '--skip-simulation' in args
    success = automation.run_full_pipeline(skip_simulation=skip_sim)
    
    if success:
        # Ask if user wants to start dashboard
        print("\nWould you like to start the web dashboard? (y/n): ", end='')
        try:
            response = input().strip().lower()
            if response in ['y', 'yes']:
                automation.start_dashboard()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
