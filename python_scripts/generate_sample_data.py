"""
Sample Data Generator
Creates mock NS3 output data for testing without running actual simulation
"""

import xml.etree.ElementTree as ET
import random
from pathlib import Path


def generate_sample_flowmonitor_xml(output_path):
    """Generate sample FlowMonitor XML file with realistic data"""
    
    # Create root element
    root = ET.Element("FlowMonitor")
    
    # Create Ipv4FlowClassifier
    classifier = ET.SubElement(root, "Ipv4FlowClassifier")
    
    # Define flows with source and destination
    flow_configs = [
        {"src": "10.1.1.1", "dst": "10.1.5.2", "proto": "17", "sport": "49153", "dport": "9"},
        {"src": "10.1.2.1", "dst": "10.1.5.2", "proto": "17", "sport": "49154", "dport": "9"},
        {"src": "10.1.3.1", "dst": "10.1.5.2", "proto": "6", "sport": "49155", "dport": "50000"},
    ]
    
    for i, config in enumerate(flow_configs, 1):
        flow = ET.SubElement(classifier, "Flow", 
                           flowId=str(i),
                           sourceAddress=config["src"],
                           destinationAddress=config["dst"],
                           protocol=config["proto"],
                           sourcePort=config["sport"],
                           destinationPort=config["dport"])
    
    # Create FlowStats
    flow_stats = ET.SubElement(root, "FlowStats")
    
    # Generate realistic flow statistics
    base_time = 2000000000  # 2 seconds in nanoseconds
    
    for i in range(1, 4):
        # Random but realistic values
        tx_packets = random.randint(500, 1500)
        rx_packets = int(tx_packets * random.uniform(0.95, 1.0))  # 95-100% delivery
        lost_packets = tx_packets - rx_packets
        
        tx_bytes = tx_packets * 1024
        rx_bytes = rx_packets * 1024
        
        duration = 15000000000  # 15 seconds in nanoseconds
        avg_delay = random.uniform(5, 25) * 1000000  # 5-25 ms in nanoseconds
        avg_jitter = random.uniform(1, 8) * 1000000  # 1-8 ms in nanoseconds
        
        delay_sum = avg_delay * rx_packets
        jitter_sum = avg_jitter * (rx_packets - 1) if rx_packets > 1 else 0
        
        flow = ET.SubElement(flow_stats, "Flow",
                           flowId=str(i),
                           timeFirstTxPacket=f"{base_time}ns",
                           timeLastTxPacket=f"{base_time + duration}ns",
                           timeFirstRxPacket=f"{base_time + int(avg_delay)}ns",
                           timeLastRxPacket=f"{base_time + duration + int(avg_delay)}ns",
                           delaySum=f"{int(delay_sum)}ns",
                           jitterSum=f"{int(jitter_sum)}ns",
                           txBytes=str(tx_bytes),
                           rxBytes=str(rx_bytes),
                           txPackets=str(tx_packets),
                           rxPackets=str(rx_packets),
                           lostPackets=str(lost_packets))
    
    # Write to file
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(output_path, encoding="utf-8", xml_declaration=True)
    
    print(f"✓ Generated sample FlowMonitor XML: {output_path}")


def generate_sample_trace_file(output_path):
    """Generate sample ASCII trace file"""
    
    with open(output_path, 'w') as f:
        f.write("# NS3 Network Trace File - Sample Data\n")
        f.write("# Format: event time node packet_id\n\n")
        
        # Generate some sample trace entries
        time = 2.0
        for i in range(100):
            event = random.choice(['+', 'r', '-'])
            node = random.randint(0, 5)
            packet_id = i
            f.write(f"{event} {time:.6f} /NodeList/{node} PacketId={packet_id}\n")
            time += random.uniform(0.01, 0.05)
    
    print(f"✓ Generated sample trace file: {output_path}")


def main():
    """Generate sample data"""
    print("\n" + "=" * 60)
    print("Sample Data Generator")
    print("=" * 60 + "\n")
    
    output_dir = Path(__file__).parent.parent / 'ns3_simulations' / 'output'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate sample files
    generate_sample_flowmonitor_xml(output_dir / 'network-monitor-flowmon.xml')
    generate_sample_trace_file(output_dir / 'network-monitor.tr')
    
    print("\n✓ Sample data generation complete!")
    print(f"Files saved to: {output_dir}")
    print("\nYou can now run: python main.py --skip-sim")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()
