#!/usr/bin/env python3
"""
Dashboard Launcher
Runs the Flask dashboard from the correct directory
"""

import sys
import os
from pathlib import Path

# Get project root
PROJECT_ROOT = Path(__file__).parent

# Change to project root
os.chdir(PROJECT_ROOT)

# Add python_scripts to path
sys.path.insert(0, str(PROJECT_ROOT / 'python_scripts'))

# Now import and run dashboard
if __name__ == '__main__':
    print("\n╔══════════════════════════════════════════════════════════════════════╗")
    print("║              🌐 Network Monitoring Dashboard 🌐                     ║")
    print("╚══════════════════════════════════════════════════════════════════════╝\n")
    print(f"Working directory: {PROJECT_ROOT}")
    print(f"Template folder: {PROJECT_ROOT / 'templates'}")
    print(f"Dashboard URL: http://localhost:5000\n")
    print("Starting Flask server...\n")
    
    import dashboard
    dashboard.app.run(host='0.0.0.0', port=5000, debug=True)
