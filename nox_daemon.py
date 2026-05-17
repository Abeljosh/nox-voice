"""
Nox Daemon - Always-on background voice assistant
Runs as a macOS Launch Agent
"""

import sys
import os
import signal
import daemon
import lockfile
import logging

# Setup logging
LOG_DIR = os.path.expanduser("~/Library/Logs/nox")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "nox.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

PID_FILE = os.path.expanduser("~/Library/Application Support/nox/nox.pid")
os.makedirs(os.path.dirname(PID_FILE), exist_ok=True)

def run_nox():
    """Import and run the main Nox voice assistant."""
    sys.path.insert(0, os.path.dirname(__file__))
    import nox_fast
    nox_fast.main()

def cleanup(signum, frame):
    """Handle shutdown signal."""
    logging.info("Nox daemon shutting down")
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGTERM, cleanup)
    signal.signal(signal.SIGINT, cleanup)

    # Write PID file
    with open(PID_FILE, 'w') as f:
        f.write(str(os.getpid()))

    logging.info("Nox daemon starting")
    run_nox()
