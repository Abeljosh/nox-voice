"""
EA Monitor - Tracks MetaTrader Expert Advisors
Reads logs and trade history from MT4/MT5 via CrossOver
"""

import os
import re
import json
from datetime import datetime, timedelta
from pathlib import Path

# MT5 paths (CrossOver)
MT5_BASE = Path.home() / "Library/Application Support/CrossOver/Bottles/MT5/drive_c/Program Files/MetaTrader 5 IC Markets Global"
MT5_LOGS = MT5_BASE / "logs"
MT5_EXPERTS = MT5_BASE / "MQL5/Experts"
MT5_FILES = MT5_BASE / "MQL5/Files"

# MT4 paths (CrossOver)
MT4_BASE = Path.home() / "Library/Application Support/CrossOver/Bottles/MT4/drive_c/Program Files/MetaTrader 4"
MT4_LOGS = MT4_BASE / "logs"
MT4_EXPERTS = MT4_BASE / "MQL4/Experts"

def get_ea_list(platform="mt5"):
    """List all installed Expert Advisors."""
    experts_dir = MT5_EXPERTS if platform == "mt5" else MT4_EXPERTS
    eas = []
    if experts_dir.exists():
        for root, dirs, files in os.walk(experts_dir):
            for f in files:
                if f.endswith(('.ex5', '.ex4')):
                    eas.append(f.replace('.ex5', '').replace('.ex4', ''))
    return eas

def get_recent_logs(platform="mt5", days=3):
    """Get recent log entries."""
    logs_dir = MT5_LOGS if platform == "mt5" else MT4_LOGS
    entries = []
    if logs_dir.exists():
        for log_file in sorted(logs_dir.glob("*.log"), reverse=True)[:days]:
            try:
                with open(log_file, 'r', errors='ignore') as f:
                    entries.append({
                        "date": log_file.stem,
                        "content": f.read()[-2000:]  # last 2000 chars
                    })
            except:
                pass
    return entries

def parse_trade_results(log_content):
    """Parse trade results from log content."""
    trades = []
    # Look for trade patterns in logs
    patterns = [
        r'(\d{2}:\d{2}:\d{2}).*?(buy|sell)\s+(\d+\.?\d*)\s+(\w+).*?(\d+\.?\d*)',
        r'(\w+)\s+(opened|closed)\s+at\s+(\d+\.?\d*)',
        r'profit[:\s]+(-?\d+\.?\d*)',
    ]
    for pattern in patterns:
        matches = re.findall(pattern, log_content, re.IGNORECASE)
        if matches:
            trades.extend(matches)
    return trades

def get_ea_status():
    """Get status of all EAs across platforms."""
    status = {"mt4": {}, "mt5": {}}

    for platform in ["mt4", "mt5"]:
        eas = get_ea_list(platform)
        logs = get_recent_logs(platform, days=1)

        for ea in eas:
            status[platform][ea] = {
                "installed": True,
                "recent_activity": False
            }

            # Check logs for EA activity
            for log in logs:
                if ea.lower() in log["content"].lower():
                    status[platform][ea]["recent_activity"] = True
                    break

    return status

def format_status_for_voice():
    """Format EA status for voice output."""
    status = get_ea_status()
    lines = []

    for platform in ["mt5", "mt4"]:
        eas = status[platform]
        if eas:
            active = [name for name, info in eas.items() if info["recent_activity"]]
            inactive = [name for name, info in eas.items() if not info["recent_activity"]]
            lines.append(f"{platform.upper()}: {len(eas)} EAs installed")
            if active:
                lines.append(f"  Active: {', '.join(active[:5])}")
            if inactive:
                lines.append(f"  Inactive: {len(inactive)}")

    return ". ".join(lines) if lines else "No EAs found."

if __name__ == "__main__":
    print(format_status_for_voice())
