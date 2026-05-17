#!/bin/bash
# Nox control script
# Usage: ./noxctl.sh [start|stop|status|logs]

case "$1" in
    start)
        launchctl load ~/Library/LaunchAgents/com.nox.voice.plist 2>/dev/null
        echo "Nox daemon started"
        ;;
    stop)
        launchctl unload ~/Library/LaunchAgents/com.nox.voice.plist 2>/dev/null
        # Also kill any running nox processes
        pkill -f "nox_daemon.py" 2>/dev/null
        echo "Nox daemon stopped"
        ;;
    restart)
        $0 stop
        sleep 1
        $0 start
        ;;
    status)
        if launchctl list | grep -q "com.nox.voice"; then
            echo "Nox daemon: RUNNING"
            if [ -f ~/Library/Application\ Support/nox/nox.pid ]; then
                PID=$(cat ~/Library/Application\ Support/nox/nox.pid)
                echo "PID: $PID"
            fi
        else
            echo "Nox daemon: STOPPED"
        fi
        ;;
    logs)
        tail -f ~/Library/Logs/nox/nox.log
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs}"
        exit 1
        ;;
esac
