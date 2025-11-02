"""
Network Visualization Module
Generates static graphs and charts for network performance analysis
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import json
import numpy as np
from pathlib import Path
from datetime import datetime


class NetworkVisualizer:
    """Create visualizations for network performance metrics"""
    
    def __init__(self, data_dir='../data/processed', output_dir='../data/processed'):
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.flows = []
        self.metrics = {}
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
        plt.rcParams['font.size'] = 10
    
    def load_data(self, flows_file=None, metrics_file=None):
        """
        Load flow data and metrics from JSON files
        
        Args:
            flows_file: Path to flows JSON file
            metrics_file: Path to metrics JSON file
            
        Returns:
            True if successful, False otherwise
        """
        # Load flows
        if flows_file is None:
            flows_files = sorted(self.data_dir.glob('flows_*.json'))
            if flows_files:
                flows_file = flows_files[-1]
        
        if flows_file and Path(flows_file).exists():
            try:
                with open(flows_file, 'r') as f:
                    data = json.load(f)
                    self.flows = data.get('flows', [])
                    print(f"Loaded {len(self.flows)} flows")
            except Exception as e:
                print(f"ERROR loading flows: {e}")
                return False
        
        # Load metrics
        if metrics_file is None:
            metrics_files = sorted(self.data_dir.glob('metrics_*.json'))
            if metrics_files:
                metrics_file = metrics_files[-1]
        
        if metrics_file and Path(metrics_file).exists():
            try:
                with open(metrics_file, 'r') as f:
                    self.metrics = json.load(f)
                    print(f"Loaded metrics")
            except Exception as e:
                print(f"ERROR loading metrics: {e}")
        
        return len(self.flows) > 0
    
    def plot_throughput_per_flow(self, save_path=None):
        """Create bar chart of throughput per flow"""
        if not self.flows:
            print("No flow data available")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        flow_ids = [f['flow_id'] for f in self.flows]
        throughputs = [f['throughput_mbps'] for f in self.flows]
        
        colors = sns.color_palette("husl", len(flow_ids))
        bars = ax.bar(flow_ids, throughputs, color=colors, edgecolor='black', linewidth=1.2)
        
        ax.set_xlabel('Flow ID', fontsize=12, fontweight='bold')
        ax.set_ylabel('Throughput (Mbps)', fontsize=12, fontweight='bold')
        ax.set_title('Network Throughput per Flow', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}',
                   ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.output_dir / 'throughput_per_flow.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return save_path
    
    def plot_delay_distribution(self, save_path=None):
        """Create histogram of delay distribution"""
        if not self.flows:
            print("No flow data available")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        delays = [f['avg_delay_ms'] for f in self.flows if f['avg_delay_ms'] > 0]
        
        if not delays:
            print("No delay data available")
            return None
        
        n, bins, patches = ax.hist(delays, bins=15, color='skyblue', 
                                   edgecolor='black', linewidth=1.2, alpha=0.7)
        
        # Color code based on delay thresholds
        for i, patch in enumerate(patches):
            if bins[i] < 20:
                patch.set_facecolor('green')
            elif bins[i] < 50:
                patch.set_facecolor('orange')
            else:
                patch.set_facecolor('red')
        
        ax.set_xlabel('Average Delay (ms)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
        ax.set_title('End-to-End Delay Distribution', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add mean line
        mean_delay = np.mean(delays)
        ax.axvline(mean_delay, color='red', linestyle='--', linewidth=2, 
                  label=f'Mean: {mean_delay:.2f} ms')
        ax.legend()
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.output_dir / 'delay_distribution.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return save_path
    
    def plot_packet_loss_comparison(self, save_path=None):
        """Create bar chart comparing packet loss across flows"""
        if not self.flows:
            print("No flow data available")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        flow_ids = [f['flow_id'] for f in self.flows]
        loss_ratios = [f['packet_loss_ratio'] for f in self.flows]
        
        # Color code based on loss severity
        colors = ['green' if lr < 2 else 'orange' if lr < 5 else 'red' 
                 for lr in loss_ratios]
        
        bars = ax.bar(flow_ids, loss_ratios, color=colors, 
                     edgecolor='black', linewidth=1.2)
        
        ax.set_xlabel('Flow ID', fontsize=12, fontweight='bold')
        ax.set_ylabel('Packet Loss (%)', fontsize=12, fontweight='bold')
        ax.set_title('Packet Loss Comparison per Flow', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}%',
                   ha='center', va='bottom', fontsize=9)
        
        # Add threshold lines
        ax.axhline(2, color='orange', linestyle='--', alpha=0.5, label='Warning (2%)')
        ax.axhline(5, color='red', linestyle='--', alpha=0.5, label='Critical (5%)')
        ax.legend()
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.output_dir / 'packet_loss_comparison.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return save_path
    
    def plot_jitter_analysis(self, save_path=None):
        """Create box plot for jitter analysis"""
        if not self.flows:
            print("No flow data available")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        jitters = [f['avg_jitter_ms'] for f in self.flows if f['avg_jitter_ms'] > 0]
        
        if not jitters:
            print("No jitter data available")
            return None
        
        bp = ax.boxplot([jitters], vert=True, patch_artist=True,
                        labels=['All Flows'],
                        boxprops=dict(facecolor='lightblue', color='blue'),
                        whiskerprops=dict(color='blue'),
                        capprops=dict(color='blue'),
                        medianprops=dict(color='red', linewidth=2))
        
        ax.set_ylabel('Jitter (ms)', fontsize=12, fontweight='bold')
        ax.set_title('Network Jitter Analysis', fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add statistics text
        stats_text = f'Mean: {np.mean(jitters):.2f} ms\n'
        stats_text += f'Median: {np.median(jitters):.2f} ms\n'
        stats_text += f'Std Dev: {np.std(jitters):.2f} ms'
        
        ax.text(0.98, 0.97, stats_text, transform=ax.transAxes,
               fontsize=10, verticalalignment='top', horizontalalignment='right',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.output_dir / 'jitter_analysis.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return save_path
    
    def plot_performance_comparison(self, save_path=None):
        """Create multi-metric comparison chart"""
        if not self.flows:
            print("No flow data available")
            return None
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Network Performance Overview', fontsize=16, fontweight='bold')
        
        flow_ids = [f['flow_id'] for f in self.flows]
        
        # Throughput
        ax1 = axes[0, 0]
        throughputs = [f['throughput_mbps'] for f in self.flows]
        ax1.bar(flow_ids, throughputs, color='steelblue', edgecolor='black')
        ax1.set_xlabel('Flow ID')
        ax1.set_ylabel('Throughput (Mbps)')
        ax1.set_title('Throughput')
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Delay
        ax2 = axes[0, 1]
        delays = [f['avg_delay_ms'] for f in self.flows]
        ax2.bar(flow_ids, delays, color='coral', edgecolor='black')
        ax2.set_xlabel('Flow ID')
        ax2.set_ylabel('Delay (ms)')
        ax2.set_title('Average Delay')
        ax2.grid(True, alpha=0.3, axis='y')
        
        # Jitter
        ax3 = axes[1, 0]
        jitters = [f['avg_jitter_ms'] for f in self.flows]
        ax3.bar(flow_ids, jitters, color='lightgreen', edgecolor='black')
        ax3.set_xlabel('Flow ID')
        ax3.set_ylabel('Jitter (ms)')
        ax3.set_title('Average Jitter')
        ax3.grid(True, alpha=0.3, axis='y')
        
        # Packet Loss
        ax4 = axes[1, 1]
        loss_ratios = [f['packet_loss_ratio'] for f in self.flows]
        colors = ['green' if lr < 2 else 'orange' if lr < 5 else 'red' 
                 for lr in loss_ratios]
        ax4.bar(flow_ids, loss_ratios, color=colors, edgecolor='black')
        ax4.set_xlabel('Flow ID')
        ax4.set_ylabel('Packet Loss (%)')
        ax4.set_title('Packet Loss Ratio')
        ax4.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.output_dir / 'performance_comparison.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return save_path
    
    def plot_network_health_dashboard(self, save_path=None):
        """Create comprehensive network health dashboard"""
        if not self.flows or not self.metrics:
            print("Insufficient data for dashboard")
            return None
        
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        fig.suptitle('Network Health Dashboard', fontsize=18, fontweight='bold')
        
        # Overall metrics display
        ax_metrics = fig.add_subplot(gs[0, :])
        ax_metrics.axis('off')
        
        metrics_text = "OVERALL NETWORK PERFORMANCE\n\n"
        
        if 'throughput' in self.metrics:
            t = self.metrics['throughput']
            metrics_text += f"📊 Avg Throughput: {t.get('mean_throughput_mbps', 0):.2f} Mbps  |  "
        
        if 'delay' in self.metrics:
            d = self.metrics['delay']
            metrics_text += f"⏱️  Avg Delay: {d.get('mean_delay_ms', 0):.2f} ms  |  "
        
        if 'packet_loss' in self.metrics:
            p = self.metrics['packet_loss']
            metrics_text += f"📉 Packet Loss: {p.get('overall_loss_ratio', 0):.2f}%"
        
        ax_metrics.text(0.5, 0.5, metrics_text, ha='center', va='center',
                       fontsize=14, fontweight='bold',
                       bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        # Throughput chart
        ax1 = fig.add_subplot(gs[1, 0])
        flow_ids = [f['flow_id'] for f in self.flows]
        throughputs = [f['throughput_mbps'] for f in self.flows]
        ax1.bar(flow_ids, throughputs, color='steelblue')
        ax1.set_title('Throughput per Flow', fontweight='bold')
        ax1.set_xlabel('Flow ID')
        ax1.set_ylabel('Mbps')
        ax1.grid(True, alpha=0.3)
        
        # Delay chart
        ax2 = fig.add_subplot(gs[1, 1])
        delays = [f['avg_delay_ms'] for f in self.flows]
        ax2.bar(flow_ids, delays, color='coral')
        ax2.set_title('Delay per Flow', fontweight='bold')
        ax2.set_xlabel('Flow ID')
        ax2.set_ylabel('ms')
        ax2.grid(True, alpha=0.3)
        
        # Packet loss chart
        ax3 = fig.add_subplot(gs[1, 2])
        loss_ratios = [f['packet_loss_ratio'] for f in self.flows]
        colors = ['green' if lr < 2 else 'orange' if lr < 5 else 'red' 
                 for lr in loss_ratios]
        ax3.bar(flow_ids, loss_ratios, color=colors)
        ax3.set_title('Packet Loss per Flow', fontweight='bold')
        ax3.set_xlabel('Flow ID')
        ax3.set_ylabel('%')
        ax3.grid(True, alpha=0.3)
        
        # Performance metrics pie chart
        ax4 = fig.add_subplot(gs[2, 0])
        if 'packet_loss' in self.metrics:
            p = self.metrics['packet_loss']
            loss_flows = p.get('flows_with_loss', 0)
            healthy_flows = len(self.flows) - loss_flows
            
            ax4.pie([healthy_flows, loss_flows], 
                   labels=['Healthy', 'With Loss'],
                   colors=['green', 'red'],
                   autopct='%1.1f%%',
                   startangle=90)
            ax4.set_title('Flow Health Status', fontweight='bold')
        
        # Delay distribution
        ax5 = fig.add_subplot(gs[2, 1])
        delays_nonzero = [d for d in delays if d > 0]
        if delays_nonzero:
            ax5.hist(delays_nonzero, bins=10, color='skyblue', edgecolor='black')
            ax5.set_title('Delay Distribution', fontweight='bold')
            ax5.set_xlabel('Delay (ms)')
            ax5.set_ylabel('Count')
            ax5.grid(True, alpha=0.3)
        
        # Network quality gauge
        ax6 = fig.add_subplot(gs[2, 2])
        
        # Calculate overall network quality score (0-100)
        quality_score = 100
        
        if 'packet_loss' in self.metrics:
            loss = self.metrics['packet_loss'].get('overall_loss_ratio', 0)
            quality_score -= min(loss * 10, 30)  # Max 30 points deduction
        
        if 'delay' in self.metrics:
            avg_delay = self.metrics['delay'].get('mean_delay_ms', 0)
            if avg_delay > 50:
                quality_score -= min((avg_delay - 50) / 2, 30)  # Max 30 points
        
        quality_score = max(0, quality_score)
        
        # Draw gauge
        theta = np.linspace(0, np.pi, 100)
        r = np.ones_like(theta)
        
        # Color sections
        ax6.fill_between(theta[:33], 0, r[:33], color='red', alpha=0.3)
        ax6.fill_between(theta[33:66], 0, r[33:66], color='yellow', alpha=0.3)
        ax6.fill_between(theta[66:], 0, r[66:], color='green', alpha=0.3)
        
        # Pointer
        pointer_angle = (quality_score / 100) * np.pi
        ax6.plot([0, np.cos(pointer_angle)], [0, np.sin(pointer_angle)], 
                'k-', linewidth=3)
        
        ax6.set_xlim(-1.2, 1.2)
        ax6.set_ylim(-0.2, 1.2)
        ax6.axis('off')
        ax6.set_title('Network Quality Score', fontweight='bold')
        ax6.text(0, -0.1, f'{quality_score:.1f}/100', ha='center', fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.output_dir / 'network_health_dashboard.png'
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Saved: {save_path}")
        plt.close()
        
        return save_path
    
    def generate_all_visualizations(self):
        """Generate all visualization charts"""
        print("\n" + "=" * 50)
        print("Generating Network Visualizations")
        print("=" * 50 + "\n")
        
        charts = []
        
        charts.append(self.plot_throughput_per_flow())
        charts.append(self.plot_delay_distribution())
        charts.append(self.plot_packet_loss_comparison())
        charts.append(self.plot_jitter_analysis())
        charts.append(self.plot_performance_comparison())
        charts.append(self.plot_network_health_dashboard())
        
        print("\n" + "=" * 50)
        print(f"Generated {len([c for c in charts if c])} visualizations")
        print("=" * 50 + "\n")
        
        return [c for c in charts if c]


def main():
    """Main function to demonstrate visualizer"""
    print("Network Performance Visualizer\n")
    
    # Create visualizer
    visualizer = NetworkVisualizer()
    
    # Load data
    if visualizer.load_data():
        # Generate all visualizations
        visualizer.generate_all_visualizations()
        print("Visualization generation complete!")
    else:
        print("Failed to load data. Run data_parser.py and metric_calculator.py first.")


if __name__ == '__main__':
    main()
