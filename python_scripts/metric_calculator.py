"""
Network Metric Calculator
Computes advanced performance metrics from parsed NS3 data
"""

import json
import csv
import numpy as np
from pathlib import Path
from datetime import datetime
from collections import defaultdict


class MetricCalculator:
    """Calculate network performance metrics from flow data"""
    
    def __init__(self, data_dir='../data/processed'):
        self.data_dir = Path(data_dir)
        self.flows = []
        self.metrics = {}
        self.time_series = defaultdict(list)
    
    def load_flow_data(self, json_file=None):
        """
        Load flow data from JSON file
        
        Args:
            json_file: Path to JSON file with flow data
            
        Returns:
            True if successful, False otherwise
        """
        if json_file is None:
            # Find the most recent JSON file
            json_files = sorted(self.data_dir.glob('flows_*.json'))
            if not json_files:
                print("No flow data files found")
                return False
            json_file = json_files[-1]
        
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
                self.flows = data.get('flows', [])
                print(f"Loaded {len(self.flows)} flows from {json_file}")
                return True
        except Exception as e:
            print(f"ERROR loading flow data: {e}")
            return False
    
    def calculate_throughput_metrics(self):
        """Calculate detailed throughput statistics"""
        if not self.flows:
            return {}
        
        throughputs = [f['throughput_mbps'] for f in self.flows]
        
        metrics = {
            'mean_throughput_mbps': np.mean(throughputs),
            'median_throughput_mbps': np.median(throughputs),
            'std_throughput_mbps': np.std(throughputs),
            'min_throughput_mbps': np.min(throughputs),
            'max_throughput_mbps': np.max(throughputs),
            'total_throughput_mbps': np.sum(throughputs),
        }
        
        return metrics
    
    def calculate_delay_metrics(self):
        """Calculate detailed delay statistics"""
        if not self.flows:
            return {}
        
        delays = [f['avg_delay_ms'] for f in self.flows if f['avg_delay_ms'] > 0]
        
        if not delays:
            return {}
        
        metrics = {
            'mean_delay_ms': np.mean(delays),
            'median_delay_ms': np.median(delays),
            'std_delay_ms': np.std(delays),
            'min_delay_ms': np.min(delays),
            'max_delay_ms': np.max(delays),
            'p95_delay_ms': np.percentile(delays, 95),
            'p99_delay_ms': np.percentile(delays, 99),
        }
        
        return metrics
    
    def calculate_jitter_metrics(self):
        """Calculate detailed jitter statistics"""
        if not self.flows:
            return {}
        
        jitters = [f['avg_jitter_ms'] for f in self.flows if f['avg_jitter_ms'] > 0]
        
        if not jitters:
            return {}
        
        metrics = {
            'mean_jitter_ms': np.mean(jitters),
            'median_jitter_ms': np.median(jitters),
            'std_jitter_ms': np.std(jitters),
            'min_jitter_ms': np.min(jitters),
            'max_jitter_ms': np.max(jitters),
        }
        
        return metrics
    
    def calculate_packet_loss_metrics(self):
        """Calculate detailed packet loss statistics"""
        if not self.flows:
            return {}
        
        total_tx = sum(f['tx_packets'] for f in self.flows)
        total_rx = sum(f['rx_packets'] for f in self.flows)
        total_lost = sum(f['lost_packets'] for f in self.flows)
        
        loss_ratios = [f['packet_loss_ratio'] for f in self.flows]
        
        metrics = {
            'total_packets_sent': total_tx,
            'total_packets_received': total_rx,
            'total_packets_lost': total_lost,
            'overall_loss_ratio': (total_lost / total_tx * 100) if total_tx > 0 else 0,
            'mean_loss_ratio': np.mean(loss_ratios),
            'max_loss_ratio': np.max(loss_ratios),
            'flows_with_loss': sum(1 for f in self.flows if f['lost_packets'] > 0),
        }
        
        return metrics
    
    def calculate_bandwidth_utilization(self, link_capacity_mbps=10.0):
        """
        Calculate bandwidth utilization percentage
        
        Args:
            link_capacity_mbps: Link capacity in Mbps
            
        Returns:
            Dictionary with utilization metrics
        """
        if not self.flows:
            return {}
        
        total_throughput = sum(f['throughput_mbps'] for f in self.flows)
        utilization = (total_throughput / link_capacity_mbps) * 100
        
        metrics = {
            'link_capacity_mbps': link_capacity_mbps,
            'total_throughput_mbps': total_throughput,
            'utilization_percentage': min(utilization, 100.0),
        }
        
        return metrics
    
    def calculate_goodput(self):
        """
        Calculate goodput (application-level throughput)
        Goodput = Successfully received data / Total time
        """
        if not self.flows:
            return {}
        
        total_rx_bytes = sum(f['rx_bytes'] for f in self.flows)
        
        # Calculate total simulation time
        if self.flows:
            max_time = max(f['time_last_rx'] for f in self.flows)
            min_time = min(f['time_first_tx'] for f in self.flows if f['time_first_tx'] > 0)
            duration = max_time - min_time
        else:
            duration = 0
        
        if duration > 0:
            goodput_mbps = (total_rx_bytes * 8.0) / (duration * 1e6)
        else:
            goodput_mbps = 0.0
        
        metrics = {
            'total_rx_bytes': total_rx_bytes,
            'duration_seconds': duration,
            'goodput_mbps': goodput_mbps,
        }
        
        return metrics
    
    def identify_bottlenecks(self):
        """Identify network bottlenecks based on metrics"""
        bottlenecks = []
        
        for flow in self.flows:
            issues = []
            
            # Check for high delay
            if flow['avg_delay_ms'] > 50:
                issues.append(f"High delay ({flow['avg_delay_ms']:.2f} ms)")
            
            # Check for high jitter
            if flow['avg_jitter_ms'] > 20:
                issues.append(f"High jitter ({flow['avg_jitter_ms']:.2f} ms)")
            
            # Check for packet loss
            if flow['packet_loss_ratio'] > 5:
                issues.append(f"Packet loss ({flow['packet_loss_ratio']:.2f}%)")
            
            # Check for low throughput
            if flow['throughput_mbps'] < 1.0 and flow['tx_packets'] > 100:
                issues.append(f"Low throughput ({flow['throughput_mbps']:.2f} Mbps)")
            
            if issues:
                bottleneck = {
                    'flow_id': flow['flow_id'],
                    'source': flow.get('source_address', 'N/A'),
                    'destination': flow.get('destination_address', 'N/A'),
                    'issues': issues,
                }
                bottlenecks.append(bottleneck)
        
        return bottlenecks
    
    def calculate_all_metrics(self):
        """Calculate all performance metrics"""
        self.metrics = {
            'throughput': self.calculate_throughput_metrics(),
            'delay': self.calculate_delay_metrics(),
            'jitter': self.calculate_jitter_metrics(),
            'packet_loss': self.calculate_packet_loss_metrics(),
            'bandwidth_utilization': self.calculate_bandwidth_utilization(),
            'goodput': self.calculate_goodput(),
            'bottlenecks': self.identify_bottlenecks(),
        }
        
        return self.metrics
    
    def generate_time_series(self, time_window=1.0):
        """
        Generate time-series data for visualization
        
        Args:
            time_window: Time window in seconds for aggregation
            
        Returns:
            Dictionary with time-series data
        """
        if not self.flows:
            return {}
        
        # Find time range
        min_time = min(f['time_first_tx'] for f in self.flows if f['time_first_tx'] > 0)
        max_time = max(f['time_last_rx'] for f in self.flows)
        
        # Create time bins
        num_bins = int((max_time - min_time) / time_window) + 1
        time_points = [min_time + i * time_window for i in range(num_bins)]
        
        # Initialize arrays
        throughput_series = [0] * num_bins
        packet_count_series = [0] * num_bins
        
        # Aggregate data into time bins
        for flow in self.flows:
            if flow['throughput_mbps'] > 0:
                # Find the time bin for this flow
                flow_time = (flow['time_first_tx'] + flow['time_last_rx']) / 2
                bin_idx = int((flow_time - min_time) / time_window)
                if 0 <= bin_idx < num_bins:
                    throughput_series[bin_idx] += flow['throughput_mbps']
                    packet_count_series[bin_idx] += flow['rx_packets']
        
        time_series = {
            'time_points': time_points,
            'throughput_mbps': throughput_series,
            'packet_count': packet_count_series,
        }
        
        return time_series
    
    def save_metrics(self, output_file=None):
        """Save calculated metrics to JSON file"""
        if output_file is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = self.data_dir / f'metrics_{timestamp}.json'
        
        try:
            with open(output_file, 'w') as f:
                json.dump(self.metrics, f, indent=2)
            
            print(f"Metrics saved to: {output_file}")
        except Exception as e:
            print(f"ERROR saving metrics: {e}")
    
    def print_metrics_summary(self):
        """Print a formatted summary of all metrics"""
        if not self.metrics:
            print("No metrics calculated yet")
            return
        
        print("\n" + "=" * 60)
        print("NETWORK PERFORMANCE METRICS SUMMARY")
        print("=" * 60)
        
        # Throughput metrics
        if 'throughput' in self.metrics:
            t = self.metrics['throughput']
            print("\n📊 THROUGHPUT METRICS:")
            print(f"  Mean: {t.get('mean_throughput_mbps', 0):.2f} Mbps")
            print(f"  Median: {t.get('median_throughput_mbps', 0):.2f} Mbps")
            print(f"  Total: {t.get('total_throughput_mbps', 0):.2f} Mbps")
            print(f"  Range: {t.get('min_throughput_mbps', 0):.2f} - {t.get('max_throughput_mbps', 0):.2f} Mbps")
        
        # Delay metrics
        if 'delay' in self.metrics:
            d = self.metrics['delay']
            print("\n⏱️  DELAY METRICS:")
            print(f"  Mean: {d.get('mean_delay_ms', 0):.2f} ms")
            print(f"  Median: {d.get('median_delay_ms', 0):.2f} ms")
            print(f"  95th Percentile: {d.get('p95_delay_ms', 0):.2f} ms")
            print(f"  99th Percentile: {d.get('p99_delay_ms', 0):.2f} ms")
        
        # Jitter metrics
        if 'jitter' in self.metrics:
            j = self.metrics['jitter']
            print("\n📈 JITTER METRICS:")
            print(f"  Mean: {j.get('mean_jitter_ms', 0):.2f} ms")
            print(f"  Median: {j.get('median_jitter_ms', 0):.2f} ms")
            print(f"  Range: {j.get('min_jitter_ms', 0):.2f} - {j.get('max_jitter_ms', 0):.2f} ms")
        
        # Packet loss metrics
        if 'packet_loss' in self.metrics:
            p = self.metrics['packet_loss']
            print("\n📉 PACKET LOSS METRICS:")
            print(f"  Overall Loss Ratio: {p.get('overall_loss_ratio', 0):.2f}%")
            print(f"  Packets Sent: {p.get('total_packets_sent', 0)}")
            print(f"  Packets Received: {p.get('total_packets_received', 0)}")
            print(f"  Packets Lost: {p.get('total_packets_lost', 0)}")
            print(f"  Flows with Loss: {p.get('flows_with_loss', 0)}")
        
        # Bandwidth utilization
        if 'bandwidth_utilization' in self.metrics:
            b = self.metrics['bandwidth_utilization']
            print("\n🔌 BANDWIDTH UTILIZATION:")
            print(f"  Link Capacity: {b.get('link_capacity_mbps', 0):.2f} Mbps")
            print(f"  Utilization: {b.get('utilization_percentage', 0):.2f}%")
        
        # Goodput
        if 'goodput' in self.metrics:
            g = self.metrics['goodput']
            print("\n✅ GOODPUT:")
            print(f"  Application Throughput: {g.get('goodput_mbps', 0):.2f} Mbps")
        
        # Bottlenecks
        if 'bottlenecks' in self.metrics and self.metrics['bottlenecks']:
            print("\n⚠️  IDENTIFIED BOTTLENECKS:")
            for i, bottleneck in enumerate(self.metrics['bottlenecks'], 1):
                print(f"\n  Bottleneck {i}:")
                print(f"    Flow: {bottleneck['flow_id']}")
                print(f"    Route: {bottleneck['source']} -> {bottleneck['destination']}")
                print(f"    Issues:")
                for issue in bottleneck['issues']:
                    print(f"      - {issue}")
        else:
            print("\n✅ No significant bottlenecks detected")
        
        print("\n" + "=" * 60 + "\n")


def main():
    """Main function to demonstrate metric calculator"""
    print("Network Metric Calculator\n")
    
    # Create calculator instance
    calculator = MetricCalculator()
    
    # Load flow data
    if calculator.load_flow_data():
        # Calculate all metrics
        calculator.calculate_all_metrics()
        
        # Print summary
        calculator.print_metrics_summary()
        
        # Save metrics
        calculator.save_metrics()
        
        print("Metric calculation complete!")
    else:
        print("Failed to load flow data. Run data_parser.py first.")


if __name__ == '__main__':
    main()
