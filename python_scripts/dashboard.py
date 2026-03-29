"""
Flask Web Dashboard for Network Monitoring
Real-time display of network performance metrics and visualizations
"""

from flask import Flask, render_template, jsonify, send_file
from flask_cors import CORS
import json
from pathlib import Path
from datetime import datetime
import os

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent

app = Flask(__name__, 
            template_folder=str(PROJECT_ROOT / 'templates'),
            static_folder=str(PROJECT_ROOT / 'static'))
CORS(app)

# Configuration
DATA_DIR = PROJECT_ROOT / 'data' / 'processed'
STATIC_DIR = PROJECT_ROOT / 'static'


def get_latest_file(pattern):
    """Get the most recent file matching a pattern"""
    files = sorted(DATA_DIR.glob(pattern))
    return files[-1] if files else None


def load_flows():
    """Load flow data from JSON"""
    try:
        flows_file = get_latest_file('flows_*.json')
        if flows_file and flows_file.exists():
            with open(flows_file, 'r') as f:
                data = json.load(f)
                return data.get('flows', [])
    except Exception as e:
        print(f"Error loading flows: {e}")
    return []


def load_metrics():
    """Load metrics from JSON"""
    try:
        metrics_file = get_latest_file('metrics_*.json')
        if metrics_file and metrics_file.exists():
            with open(metrics_file, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading metrics: {e}")
    return {}


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('live_dashboard.html')

@app.route('/static-dashboard')
def static_dashboard():
    """Static dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/flows')
def api_flows():
    """API endpoint for flow data"""
    try:
        flows = load_flows()
        return jsonify({
            'status': 'success',
            'count': len(flows),
            'flows': flows
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/metrics')
def api_metrics():
    """API endpoint for metrics data"""
    try:
        metrics = load_metrics()
        return jsonify({
            'status': 'success',
            'metrics': metrics
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/summary')
def api_summary():
    """API endpoint for summary statistics"""
    try:
        flows = load_flows()
        metrics = load_metrics()
        
        summary = {
            'timestamp': datetime.now().isoformat(),
            'total_flows': len(flows),
            'average_throughput': 0,
            'average_delay': 0,
            'packet_loss_ratio': 0,
            'network_health': 'Unknown'
        }
        
        if metrics:
            if 'throughput' in metrics:
                summary['average_throughput'] = metrics['throughput'].get('mean_throughput_mbps', 0)
            
            if 'delay' in metrics:
                summary['average_delay'] = metrics['delay'].get('mean_delay_ms', 0)
            
            if 'packet_loss' in metrics:
                summary['packet_loss_ratio'] = metrics['packet_loss'].get('overall_loss_ratio', 0)
            
            # Determine network health
            loss = summary['packet_loss_ratio']
            delay = summary['average_delay']
            
            if loss < 2 and delay < 20:
                summary['network_health'] = 'Excellent'
            elif loss < 5 and delay < 50:
                summary['network_health'] = 'Good'
            elif loss < 10 and delay < 100:
                summary['network_health'] = 'Fair'
            else:
                summary['network_health'] = 'Poor'
        
        return jsonify({
            'status': 'success',
            'summary': summary
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/api/charts/<chart_name>')
def api_chart(chart_name):
    """Serve chart images"""
    chart_file = DATA_DIR / f'{chart_name}.png'
    if chart_file.exists():
        return send_file(chart_file, mimetype='image/png')
    return jsonify({'status': 'error', 'message': 'Chart not found'}), 404


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("Network Monitoring Dashboard")
    print("=" * 60)
    print("\nStarting Flask server...")
    print("Dashboard will be available at: http://localhost:5000")
    print("\nPress CTRL+C to stop the server\n")
    print("=" * 60 + "\n")
    
    # Use threaded mode for better performance
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True, use_reloader=False)
