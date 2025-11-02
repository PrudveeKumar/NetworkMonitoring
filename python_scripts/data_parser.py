"""
NS3 Output Data Parser
Extracts performance metrics from NS3 FlowMonitor XML files and trace files
"""

import xml.etree.ElementTree as ET
import json
import csv
import os
from pathlib import Path
from datetime import datetime


class NS3DataParser:
    """Parser for NS3 simulation output files"""
    
    def __init__(self, output_dir='../ns3_simulations/output', data_dir='../data'):
        self.output_dir = Path(output_dir)
        self.data_dir = Path(data_dir)
        self.raw_data_dir = self.data_dir / 'raw'
        self.processed_data_dir = self.data_dir / 'processed'
        
        # Create directories if they don't exist
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        
        self.flows_data = []
        self.statistics = {}
    
    def parse_flowmonitor_xml(self, xml_file=None):
        """
        Parse NS3 FlowMonitor XML file to extract flow statistics
        
        Args:
            xml_file: Path to FlowMonitor XML file (default: auto-detect)
            
        Returns:
            List of flow dictionaries with metrics
        """
        if xml_file is None:
            xml_file = self.output_dir / 'network-monitor-flowmon.xml'
        
        if not os.path.exists(xml_file):
            print(f"ERROR: FlowMonitor XML file not found: {xml_file}")
            return []
        
        print(f"Parsing FlowMonitor XML: {xml_file}")
        
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # Extract flow statistics
            flows = []
            
            # Get FlowStats elements
            for flow_stats in root.findall('.//FlowStats/Flow'):
                flow_id = flow_stats.get('flowId')
                
                # Extract attributes
                flow_data = {
                    'flow_id': int(flow_id),
                    'time_first_tx': float(flow_stats.get('timeFirstTxPacket', '0').replace('ns', '')) / 1e9,
                    'time_last_tx': float(flow_stats.get('timeLastTxPacket', '0').replace('ns', '')) / 1e9,
                    'time_first_rx': float(flow_stats.get('timeFirstRxPacket', '0').replace('ns', '')) / 1e9,
                    'time_last_rx': float(flow_stats.get('timeLastRxPacket', '0').replace('ns', '')) / 1e9,
                    'tx_bytes': int(flow_stats.get('txBytes', 0)),
                    'rx_bytes': int(flow_stats.get('rxBytes', 0)),
                    'tx_packets': int(flow_stats.get('txPackets', 0)),
                    'rx_packets': int(flow_stats.get('rxPackets', 0)),
                    'lost_packets': int(flow_stats.get('lostPackets', 0)),
                    'delay_sum': float(flow_stats.get('delaySum', '0').replace('ns', '')) / 1e9,
                    'jitter_sum': float(flow_stats.get('jitterSum', '0').replace('ns', '')) / 1e9,
                }
                
                # Calculate derived metrics
                duration = flow_data['time_last_rx'] - flow_data['time_first_rx']
                
                if duration > 0:
                    flow_data['throughput_mbps'] = (flow_data['rx_bytes'] * 8.0) / (duration * 1e6)
                else:
                    flow_data['throughput_mbps'] = 0.0
                
                if flow_data['rx_packets'] > 0:
                    flow_data['avg_delay_ms'] = (flow_data['delay_sum'] / flow_data['rx_packets']) * 1000
                else:
                    flow_data['avg_delay_ms'] = 0.0
                
                if flow_data['rx_packets'] > 1:
                    flow_data['avg_jitter_ms'] = (flow_data['jitter_sum'] / (flow_data['rx_packets'] - 1)) * 1000
                else:
                    flow_data['avg_jitter_ms'] = 0.0
                
                if flow_data['tx_packets'] > 0:
                    flow_data['packet_loss_ratio'] = (flow_data['lost_packets'] / flow_data['tx_packets']) * 100
                else:
                    flow_data['packet_loss_ratio'] = 0.0
                
                flows.append(flow_data)
            
            # Get flow classifier info
            ipv4_classifier = root.find('.//Ipv4FlowClassifier')
            if ipv4_classifier is not None:
                for idx, flow_elem in enumerate(ipv4_classifier.findall('Flow')):
                    flow_id = int(flow_elem.get('flowId'))
                    
                    # Find matching flow in our list
                    for flow in flows:
                        if flow['flow_id'] == flow_id:
                            flow['source_address'] = flow_elem.get('sourceAddress')
                            flow['destination_address'] = flow_elem.get('destinationAddress')
                            flow['protocol'] = flow_elem.get('protocol')
                            flow['source_port'] = flow_elem.get('sourcePort')
                            flow['destination_port'] = flow_elem.get('destinationPort')
                            break
            
            self.flows_data = flows
            print(f"Successfully parsed {len(flows)} flows")
            return flows
            
        except Exception as e:
            print(f"ERROR parsing FlowMonitor XML: {e}")
            return []
    
    def parse_trace_file(self, trace_file=None):
        """
        Parse NS3 ASCII trace file for additional packet-level details
        
        Args:
            trace_file: Path to trace file (default: auto-detect)
            
        Returns:
            Dictionary with trace statistics
        """
        if trace_file is None:
            trace_file = self.output_dir / 'network-monitor.tr'
        
        if not os.path.exists(trace_file):
            print(f"WARNING: Trace file not found: {trace_file}")
            return {}
        
        print(f"Parsing trace file: {trace_file}")
        
        trace_stats = {
            'total_events': 0,
            'send_events': 0,
            'receive_events': 0,
            'drop_events': 0,
        }
        
        try:
            with open(trace_file, 'r') as f:
                for line in f:
                    trace_stats['total_events'] += 1
                    
                    if '+' in line:
                        trace_stats['send_events'] += 1
                    elif 'r' in line:
                        trace_stats['receive_events'] += 1
                    elif 'd' in line:
                        trace_stats['drop_events'] += 1
            
            print(f"Trace file parsed: {trace_stats['total_events']} events")
            return trace_stats
            
        except Exception as e:
            print(f"ERROR parsing trace file: {e}")
            return {}
    
    def save_to_csv(self, output_file=None):
        """
        Save parsed flow data to CSV file
        
        Args:
            output_file: Output CSV file path
        """
        if output_file is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = self.processed_data_dir / f'flows_{timestamp}.csv'
        
        if not self.flows_data:
            print("No flow data to save")
            return
        
        try:
            with open(output_file, 'w', newline='') as csvfile:
                fieldnames = self.flows_data[0].keys()
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for flow in self.flows_data:
                    writer.writerow(flow)
            
            print(f"Flow data saved to CSV: {output_file}")
            
        except Exception as e:
            print(f"ERROR saving CSV: {e}")
    
    def save_to_json(self, output_file=None):
        """
        Save parsed flow data to JSON file
        
        Args:
            output_file: Output JSON file path
        """
        if output_file is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = self.processed_data_dir / f'flows_{timestamp}.json'
        
        if not self.flows_data:
            print("No flow data to save")
            return
        
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'num_flows': len(self.flows_data),
                'flows': self.flows_data,
                'statistics': self.calculate_overall_statistics()
            }
            
            with open(output_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"Flow data saved to JSON: {output_file}")
            
        except Exception as e:
            print(f"ERROR saving JSON: {e}")
    
    def calculate_overall_statistics(self):
        """
        Calculate overall network statistics from all flows
        
        Returns:
            Dictionary with aggregate statistics
        """
        if not self.flows_data:
            return {}
        
        stats = {
            'total_flows': len(self.flows_data),
            'total_tx_bytes': sum(f['tx_bytes'] for f in self.flows_data),
            'total_rx_bytes': sum(f['rx_bytes'] for f in self.flows_data),
            'total_tx_packets': sum(f['tx_packets'] for f in self.flows_data),
            'total_rx_packets': sum(f['rx_packets'] for f in self.flows_data),
            'total_lost_packets': sum(f['lost_packets'] for f in self.flows_data),
            'avg_throughput_mbps': sum(f['throughput_mbps'] for f in self.flows_data) / len(self.flows_data),
            'avg_delay_ms': sum(f['avg_delay_ms'] for f in self.flows_data) / len(self.flows_data),
            'avg_jitter_ms': sum(f['avg_jitter_ms'] for f in self.flows_data) / len(self.flows_data),
        }
        
        if stats['total_tx_packets'] > 0:
            stats['overall_packet_loss_ratio'] = (stats['total_lost_packets'] / stats['total_tx_packets']) * 100
        else:
            stats['overall_packet_loss_ratio'] = 0.0
        
        self.statistics = stats
        return stats
    
    def print_summary(self):
        """Print a summary of parsed data"""
        if not self.flows_data:
            print("No data parsed yet")
            return
        
        stats = self.calculate_overall_statistics()
        
        print("\n" + "=" * 50)
        print("NETWORK MONITORING - DATA SUMMARY")
        print("=" * 50)
        print(f"Total Flows: {stats['total_flows']}")
        print(f"Total Packets Sent: {stats['total_tx_packets']}")
        print(f"Total Packets Received: {stats['total_rx_packets']}")
        print(f"Total Packets Lost: {stats['total_lost_packets']}")
        print(f"\nPerformance Metrics:")
        print(f"  Average Throughput: {stats['avg_throughput_mbps']:.2f} Mbps")
        print(f"  Average Delay: {stats['avg_delay_ms']:.2f} ms")
        print(f"  Average Jitter: {stats['avg_jitter_ms']:.2f} ms")
        print(f"  Packet Loss Ratio: {stats['overall_packet_loss_ratio']:.2f} %")
        print("=" * 50 + "\n")
        
        print("Per-Flow Details:")
        print("-" * 50)
        for flow in self.flows_data:
            src = flow.get('source_address', 'N/A')
            dst = flow.get('destination_address', 'N/A')
            print(f"\nFlow {flow['flow_id']}: {src} -> {dst}")
            print(f"  Throughput: {flow['throughput_mbps']:.2f} Mbps")
            print(f"  Delay: {flow['avg_delay_ms']:.2f} ms")
            print(f"  Jitter: {flow['avg_jitter_ms']:.2f} ms")
            print(f"  Packet Loss: {flow['packet_loss_ratio']:.2f} %")
        print("-" * 50 + "\n")


def main():
    """Main function to demonstrate parser usage"""
    print("NS3 Data Parser - Network Monitoring Tool\n")
    
    # Create parser instance
    parser = NS3DataParser()
    
    # Parse FlowMonitor XML
    flows = parser.parse_flowmonitor_xml()
    
    if flows:
        # Parse trace file (optional)
        parser.parse_trace_file()
        
        # Print summary
        parser.print_summary()
        
        # Save data
        parser.save_to_csv()
        parser.save_to_json()
        
        print("Data parsing complete!")
    else:
        print("No data parsed. Make sure to run the NS3 simulation first.")


if __name__ == '__main__':
    main()
