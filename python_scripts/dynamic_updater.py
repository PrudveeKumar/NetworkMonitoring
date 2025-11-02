#!/usr/bin/env python3
"""
Dynamic Data Generator for Network Monitoring
Continuously generates updated simulation data to show dynamic dashboard updates
"""

import time
import random
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
import os
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from data_parser import NS3DataParser
from metric_calculator import MetricCalculator
from visualizer import NetworkVisualizer


def generate_dynamic_flowmonitor_xml(output_path, iteration=1):
    """Generate FlowMonitor XML with varying performance to simulate changes"""
    
    root = ET.Element("FlowMonitor")
    classifier = ET.SubElement(root, "Ipv4FlowClassifier")
    
    # Define flows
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
    
    # Create FlowStats with varying performance
    flow_stats = ET.SubElement(root, "FlowStats")
    base_time = 2000000000 + (iteration * 10000000000)  # Advance time
    
    for i in range(1, 4):
        # Add some randomness to simulate changing network conditions
        congestion_factor = 1.0 + (random.random() - 0.5) * 0.3  # ±15%
        loss_factor = random.uniform(0.95, 0.99)  # 1-5% loss variation
        
        tx_packets = random.randint(800, 2000) + (iteration * 100)
        rx_packets = int(tx_packets * loss_factor)
        lost_packets = tx_packets - rx_packets
        
        tx_bytes = tx_packets * 1024
        rx_bytes = rx_packets * 1024
        
        duration = 15000000000 * congestion_factor
        avg_delay = random.uniform(5, 30) * 1000000 * congestion_factor
        avg_jitter = random.uniform(1, 10) * 1000000 * congestion_factor
        
        delay_sum = avg_delay * rx_packets
        jitter_sum = avg_jitter * (rx_packets - 1) if rx_packets > 1 else 0
        
        flow = ET.SubElement(flow_stats, "Flow",
                           flowId=str(i),
                           timeFirstTxPacket=f"{base_time}ns",
                           timeLastTxPacket=f"{base_time + int(duration)}ns",
                           timeFirstRxPacket=f"{base_time + int(avg_delay)}ns",
                           timeLastRxPacket=f"{base_time + int(duration) + int(avg_delay)}ns",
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


def update_data_pipeline():
    """Run the complete data processing pipeline"""
    try:
        # Parse data
        parser = NS3DataParser()
        flows = parser.parse_flowmonitor_xml()
        
        if flows:
            parser.save_to_csv()
            parser.save_to_json()
            
            # Calculate metrics
            calculator = MetricCalculator()
            if calculator.load_flow_data():
                calculator.calculate_all_metrics()
                calculator.save_metrics()
                
                # Generate visualizations
                visualizer = NetworkVisualizer()
                if visualizer.load_data():
                    visualizer.generate_all_visualizations()
                    return True
        
        return False
    except Exception as e:
        print(f"Error in pipeline: {e}")
        return False


def main():
    """Main function for dynamic data generation"""
    print("\n" + "=" * 70)
    print("Dynamic Network Data Generator")
    print("=" * 70)
    print("\nThis script will continuously update simulation data")
    print("to demonstrate dynamic dashboard updates.")
    print("\nPress CTRL+C to stop")
    print("=" * 70 + "\n")
    
    output_dir = Path(__file__).parent.parent / 'ns3_simulations' / 'output'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    iteration = 0
    update_interval = 15  # Update every 15 seconds
    
    try:
        while True:
            iteration += 1
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            print(f"\n[{timestamp}] Update #{iteration}")
            print("-" * 70)
            
            # Generate new data
            print("  📊 Generating simulation data...")
            xml_path = output_dir / 'network-monitor-flowmon.xml'
            generate_dynamic_flowmonitor_xml(xml_path, iteration)
            
            # Process data
            print("  🔄 Processing data...")
            success = update_data_pipeline()
            
            if success:
                print("  ✅ Dashboard updated successfully!")
                print(f"  ⏰ Next update in {update_interval} seconds...")
            else:
                print("  ⚠️  Update failed, will retry...")
            
            print("-" * 70)
            
            # Wait before next update
            time.sleep(update_interval)
            
    except KeyboardInterrupt:
        print("\n\n" + "=" * 70)
        print("Dynamic data generation stopped.")
        print(f"Total updates: {iteration}")
        print("=" * 70 + "\n")


if __name__ == '__main__':
    main()
