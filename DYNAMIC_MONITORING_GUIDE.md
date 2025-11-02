# 🚀 Dynamic Monitoring Quick Start Guide

## ✅ What's New

### 1. **Longer Simulation** 
   - NS3 simulation duration increased from **20 seconds** to **120 seconds**
   - More data points for better analysis

### 2. **Dynamic Dashboard Updates**
   - Auto-refresh improved from 30 seconds to **10 seconds**
   - Real-time data updates
   - Continuous monitoring capability

### 3. **Live Data Generator**
   - New tool generates data every 15 seconds
   - Simulates changing network conditions
   - Perfect for demonstrating live monitoring

### 4. **Fixed Dashboard Errors**
   - Better error handling
   - Port conflict resolution
   - Graceful fallbacks for missing data

---

## 🎯 How to Use

### Option 1: Automatic (Recommended) ⭐

```bash
cd /home/prudvee-kumar-y/projects/NetworkMonitoring
./start_dynamic_monitoring.sh
```

This will:
- ✅ Generate initial data
- ✅ Start the web dashboard (http://localhost:5000)
- ✅ Begin automatic updates every 15 seconds
- ✅ Show live performance changes

### Option 2: Manual Control

**Terminal 1 - Start Dashboard:**
```bash
source venv/bin/activate
python python_scripts/dashboard.py
```

**Terminal 2 - Start Dynamic Updates:**
```bash
source venv/bin/activate
python python_scripts/dynamic_updater.py
```

**Terminal 3 - Run Long Simulation (with NS3):**
```bash
cd ns3_simulations
./run_simulation.sh
# Now runs for 120 seconds instead of 20
```

---

## 📊 What You'll See

### Dashboard Features:
1. **Metrics Cards** - Update every 10 seconds
   - Total flows
   - Average throughput
   - Average delay
   - Packet loss
   - Network health status

2. **Live Charts** - Refresh automatically
   - Throughput visualization
   - Delay distribution
   - Packet loss comparison
   - Jitter analysis
   - Network health dashboard
   - Performance comparison

3. **Flow Table** - Real-time status
   - Color-coded health indicators
   - Per-flow statistics
   - Source/destination tracking

### Dynamic Updates:
- Every 15 seconds, new data is generated
- Performance metrics change realistically
- Charts update automatically
- Simulates real network monitoring

---

## 🎛️ Customization

### Change Update Frequency

**Dashboard refresh (in `templates/dashboard.html`):**
```javascript
// Line 436
setInterval(loadData, 10000);  // 10 seconds
// Change to: 5000 for 5 seconds, 30000 for 30 seconds
```

**Data generation (in `python_scripts/dynamic_updater.py`):**
```python
# Line 123
update_interval = 15  # seconds
# Change to any value you want
```

### Change Simulation Duration

**NS3 simulation (in `ns3_simulations/network_topology.cc`):**
```cpp
// Line 31
double simulationTime = 120.0; // seconds
// Change to any duration (e.g., 300 for 5 minutes)
```

---

## 🔧 Troubleshooting

### Issue: Port 5000 already in use
**Solution:**
```bash
# Kill process on port 5000
sudo lsof -ti:5000 | xargs -r sudo kill -9
# Then restart
./start_dynamic_monitoring.sh
```

### Issue: Dashboard shows no data
**Solution:**
```bash
# Generate initial data
python python_scripts/generate_sample_data.py
cd python_scripts
python data_parser.py
python metric_calculator.py
python visualizer.py
# Then start dashboard
```

### Issue: Updates not showing
**Solution:**
- Check if dynamic_updater is running
- Refresh browser (F5)
- Check browser console for errors (F12)
- Verify data files are updating: `ls -lt data/processed/`

---

## 📈 Expected Behavior

### Initial State (0-30 seconds):
- Dashboard loads with sample data
- All charts displayed
- Metrics show initial values

### During Updates (30+ seconds):
- Metrics change every 10 seconds
- Charts refresh automatically
- Performance varies realistically:
  - Throughput: 0.5-1.5 Mbps
  - Delay: 10-30 ms
  - Jitter: 2-10 ms
  - Packet Loss: 1-5%

### Long-term (5+ minutes):
- Continuous monitoring demonstrated
- Trend analysis possible
- Performance patterns emerge

---

## 🎯 Use Cases

### 1. Live Demonstration
- Show dynamic network monitoring
- Demonstrate real-time updates
- Present to stakeholders

### 2. Testing & Development
- Test dashboard responsiveness
- Validate data processing
- Debug visualization issues

### 3. Education
- Teach network monitoring concepts
- Show performance variations
- Demonstrate metrics calculation

### 4. Research
- Collect time-series data
- Analyze performance trends
- Compare different scenarios

---

## 📝 Files Modified/Added

### Modified:
1. `ns3_simulations/network_topology.cc` - Increased simulation time
2. `python_scripts/dashboard.py` - Better error handling
3. `templates/dashboard.html` - Faster refresh rate

### New:
1. `python_scripts/dynamic_updater.py` - Live data generator
2. `start_dynamic_monitoring.sh` - Startup script
3. `DYNAMIC_MONITORING_GUIDE.md` - This guide

---

## 💡 Pro Tips

1. **Open dashboard in multiple browsers** to see simultaneous updates

2. **Watch the terminal** to see update progress:
   ```
   [2025-10-29 14:30:15] Update #1
   📊 Generating simulation data...
   🔄 Processing data...
   ✅ Dashboard updated successfully!
   ```

3. **Check generated files** to verify updates:
   ```bash
   watch -n 5 'ls -lht data/processed/*.png | head -3'
   ```

4. **Monitor network activity** (educational):
   ```bash
   # See how often dashboard fetches data
   watch -n 2 'lsof -i:5000 | tail -5'
   ```

---

## ✨ Keyboard Shortcuts

- **CTRL+C** - Stop all services
- **F5** - Refresh dashboard manually
- **CTRL+Shift+R** - Hard refresh (clear cache)
- **F12** - Open browser dev tools

---

## 🎉 Success Indicators

✅ You'll know it's working when:
- Dashboard opens at http://localhost:5000
- Timestamp updates every 10 seconds
- Terminal shows update messages every 15 seconds
- Charts change with new data
- Metrics vary realistically

---

## 📞 Quick Commands Reference

```bash
# Start everything
./start_dynamic_monitoring.sh

# Stop everything
Press CTRL+C in the terminal

# Restart just dashboard
pkill -f dashboard.py
python python_scripts/dashboard.py

# Restart just updater
pkill -f dynamic_updater.py
python python_scripts/dynamic_updater.py

# Check if services are running
ps aux | grep -E "(dashboard|dynamic_updater)"

# View dashboard logs
tail -f /path/to/logs  # (if logging enabled)
```

---

## 🏆 Achievement Unlocked!

You now have:
- ✅ 2-minute long simulations (120 seconds)
- ✅ Live dashboard with 10-second updates
- ✅ Automatic data generation every 15 seconds
- ✅ Fixed dashboard errors
- ✅ Professional monitoring system

**Perfect for demos, education, and real-time monitoring!** 🚀

---

**Need help?** Check the main documentation files:
- `README.md` - Quick start
- `DOCUMENTATION.md` - Full manual
- `IMPLEMENTATION_SUMMARY.md` - Technical details
