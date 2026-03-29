#!/bin/bash
# Auto-cleanup script to keep only recent data files

DATA_DIR="/home/prudvee-kumar-y/projects/NetworkMonitoring/data/processed"
KEEP_LAST=20  # Keep last 20 files of each type

cd "$DATA_DIR" || exit 1

echo "🧹 Cleaning up old data files..."

# Remove old flow files (keep last 20)
flow_count=$(ls -t flows_*.json 2>/dev/null | wc -l)
if [ "$flow_count" -gt "$KEEP_LAST" ]; then
    ls -t flows_*.json | tail -n +$((KEEP_LAST + 1)) | xargs rm -f
    echo "   Removed $((flow_count - KEEP_LAST)) old flow files"
fi

# Remove old metrics files (keep last 20)
metrics_count=$(ls -t metrics_*.json 2>/dev/null | wc -l)
if [ "$metrics_count" -gt "$KEEP_LAST" ]; then
    ls -t metrics_*.json | tail -n +$((KEEP_LAST + 1)) | xargs rm -f
    echo "   Removed $((metrics_count - KEEP_LAST)) old metrics files"
fi

# Remove old CSV files
csv_count=$(ls *.csv 2>/dev/null | wc -l)
if [ "$csv_count" -gt 0 ]; then
    rm -f *.csv
    echo "   Removed $csv_count old CSV files"
fi

echo "✅ Cleanup complete!"
