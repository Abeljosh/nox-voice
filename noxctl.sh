#!/bin/bash
# Nox Control v3 - Smart AI Assistant Manager
# Usage: ./noxctl.sh [command]

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

NOX_DIR="$HOME/nox-voice"
LOG_DIR="$HOME/Library/Logs/nox"
PID_DIR="$HOME/Library/Application Support/nox"

mkdir -p "$LOG_DIR" "$PID_DIR"

show_banner() {
    echo -e "${CYAN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║                    NOX AI ASSISTANT                       ║"
    echo "║                   Self-Learning • Adaptive • Smart         ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

show_status() {
    show_banner
    echo -e "${BLUE}=== SYSTEM STATUS ===${NC}"
    echo ""

    # API Server
    if lsof -ti:8888 >/dev/null 2>&1; then
        PID=$(lsof -ti:8888 | head -1)
        echo -e "  API Server:      ${GREEN}✓ RUNNING${NC} (PID: $PID)"
        echo -e "  URL:             http://localhost:8888"
    else
        echo -e "  API Server:      ${RED}✗ STOPPED${NC}"
    fi

    # Voice Daemon
    if pgrep -f "nox_daemon.py" >/dev/null; then
        PID=$(pgrep -f "nox_daemon.py" | head -1)
        echo -e "  Voice Daemon:    ${GREEN}✓ RUNNING${NC} (PID: $PID)"
    else
        echo -e "  Voice Daemon:    ${RED}✗ STOPPED${NC}"
    fi

    # AI Brain
    if pgrep -f "ai_brain.py" >/dev/null; then
        PID=$(pgrep -f "ai_brain.py" | head -1)
        echo -e "  AI Brain:        ${GREEN}✓ RUNNING${NC} (PID: $PID)"
    else
        echo -e "  AI Brain:        ${RED}✗ STOPPED${NC}"
    fi

    # Self-Learning
    if pgrep -f "self_learning.py" >/dev/null; then
        PID=$(pgrep -f "self_learning.py" | head -1)
        echo -e "  Self-Learning:   ${GREEN}✓ RUNNING${NC} (PID: $PID)"
    else
        echo -e "  Self-Learning:   ${RED}✗ STOPPED${NC}"
    fi

    # EA Monitor
    if pgrep -f "ea_monitor.py" >/dev/null; then
        PID=$(pgrep -f "ea_monitor.py" | head -1)
        echo -e "  EA Monitor:      ${GREEN}✓ RUNNING${NC} (PID: $PID)"
    else
        echo -e "  EA Monitor:      ${RED}✗ STOPPED${NC}"
    fi

    # Auto Backtest
    if pgrep -f "auto_backtest.py" >/dev/null; then
        PID=$(pgrep -f "auto_backtest.py" | head -1)
        echo -e "  Auto Backtest:   ${GREEN}✓ RUNNING${NC} (PID: $PID)"
    else
        echo -e "  Auto Backtest:   ${RED}✗ STOPPED${NC}"
    fi

    # Ollama
    if pgrep -f "ollama" >/dev/null; then
        echo -e "  Ollama:          ${GREEN}✓ RUNNING${NC}"
    else
        echo -e "  Ollama:          ${RED}✗ STOPPED${NC}"
    fi

    echo ""
    echo -e "${BLUE}=== SYSTEM RESOURCES ===${NC}"
    CPU=$(top -l 1 | grep "CPU usage" | awk '{print $3}' | sed 's/%//')
    MEM=$(vm_stat | grep "Pages active" | awk '{print $3}' | sed 's/\.//')
    DISK=$(df -h / | tail -1 | awk '{print $5}')
    BATTERY=$(pmset -g batt | grep -E "([0-9]+%)" | awk '{print $2}' | sed 's/;//')

    echo -e "  CPU:             ${CPU}%"
    echo -e "  Memory:          Active pages $MEM"
    echo -e "  Disk:            $DISK used"
    echo -e "  Battery:         $BATTERY"

    echo ""
    echo -e "${BLUE}=== EA STATUS ===${NC}"
    MT5_DIR="$HOME/Library/Application Support/CrossOver/Bottles/MT5/drive_c/Program Files/MetaTrader 5 IC Markets Global/MQL5/Experts/aj work"
    EA_COUNT=$(ls "$MT5_DIR/"*.mq5 2>/dev/null | wc -l)
    echo -e "  EAs in 'aj work': $EA_COUNT"

    if [ -f "$HOME/ea_performance.log" ]; then
        echo ""
        echo -e "${BLUE}=== RECENT EA PERFORMANCE ===${NC}"
        tail -5 "$HOME/ea_performance.log"
    fi

    if [ -f "$HOME/.nox/brain.db" ]; then
        echo ""
        echo -e "${BLUE}=== AI BRAIN ===${NC}"
        echo -e "  Database:        ~/.nox/brain.db"
        echo -e "  Learning:        Active"
    fi
}

start_all() {
    show_banner
    echo -e "${BLUE}Starting all Nox services...${NC}"
    echo ""

    cd "$NOX_DIR"
    source venv/bin/activate

    # Start API Server
    nohup python api.py > "$LOG_DIR/api.log" 2>&1 &
    echo $! > "$PID_DIR/api.pid"
    echo -e "  API Server:      ${GREEN}✓ STARTED${NC}"

    # Start Voice Daemon
    nohup python nox_daemon.py > "$LOG_DIR/voice.log" 2>&1 &
    echo $! > "$PID_DIR/voice.pid"
    echo -e "  Voice Daemon:    ${GREEN}✓ STARTED${NC}"

    # Start AI Brain
    nohup python ai_brain.py > "$LOG_DIR/brain.log" 2>&1 &
    echo $! > "$PID_DIR/brain.pid"
    echo -e "  AI Brain:        ${GREEN}✓ STARTED${NC}"

    # Start Self-Learning
    nohup python self_learning.py > "$LOG_DIR/learning.log" 2>&1 &
    echo $! > "$PID_DIR/learning.pid"
    echo -e "  Self-Learning:   ${GREEN}✓ STARTED${NC}"

    # Start EA Monitor
    nohup python3 "$HOME/ea_monitor.py" > "$LOG_DIR/ea_monitor.log" 2>&1 &
    echo $! > "$PID_DIR/ea_monitor.pid"
    echo -e "  EA Monitor:      ${GREEN}✓ STARTED${NC}"

    # Start Auto Backtest
    nohup python3 "$HOME/auto_backtest.py" > "$LOG_DIR/backtest.log" 2>&1 &
    echo $! > "$PID_DIR/backtest.pid"
    echo -e "  Auto Backtest:   ${GREEN}✓ STARTED${NC}"

    # Enable LaunchAgents
    launchctl load ~/Library/LaunchAgents/com.nox.voice.plist 2>/dev/null
    launchctl load ~/Library/LaunchAgents/com.nox.web.plist 2>/dev/null
    echo -e "  LaunchAgents:    ${GREEN}✓ ENABLED${NC}"

    sleep 3
    echo ""
    show_status
}

stop_all() {
    show_banner
    echo -e "${BLUE}Stopping all Nox services...${NC}"
    echo ""

    # Stop API Server
    lsof -ti:8888 | xargs kill -9 2>/dev/null
    echo -e "  API Server:      ${RED}✓ STOPPED${NC}"

    # Stop Voice Daemon
    pkill -f "nox_daemon.py" 2>/dev/null
    echo -e "  Voice Daemon:    ${RED}✓ STOPPED${NC}"

    # Stop AI Brain
    pkill -f "ai_brain.py" 2>/dev/null
    echo -e "  AI Brain:        ${RED}✓ STOPPED${NC}"

    # Stop Self-Learning
    pkill -f "self_learning.py" 2>/dev/null
    echo -e "  Self-Learning:   ${RED}✓ STOPPED${NC}"

    # Stop EA Monitor
    pkill -f "ea_monitor.py" 2>/dev/null
    echo -e "  EA Monitor:      ${RED}✓ STOPPED${NC}"

    # Stop Auto Backtest
    pkill -f "auto_backtest.py" 2>/dev/null
    echo -e "  Auto Backtest:   ${RED}✓ STOPPED${NC}"

    # Disable LaunchAgents
    launchctl unload ~/Library/LaunchAgents/com.nox.voice.plist 2>/dev/null
    launchctl unload ~/Library/LaunchAgents/com.nox.web.plist 2>/dev/null
    echo -e "  LaunchAgents:    ${RED}✓ DISABLED${NC}"
}

restart_all() {
    stop_all
    sleep 3
    start_all
}

show_logs() {
    case "$2" in
        api) tail -f "$LOG_DIR/api.log" ;;
        voice) tail -f "$LOG_DIR/voice.log" ;;
        brain) tail -f "$LOG_DIR/brain.log" ;;
        learning) tail -f "$LOG_DIR/learning.log" ;;
        ea) tail -f "$LOG_DIR/ea_monitor.log" ;;
        backtest) tail -f "$LOG_DIR/backtest.log" ;;
        *) tail -f "$LOG_DIR"/*.log ;;
    esac
}

# Main command handler
case "$1" in
    start)
        start_all
        ;;
    stop)
        stop_all
        ;;
    restart)
        restart_all
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "$@"
        ;;
    *)
        show_banner
        echo -e "${BLUE}Usage:${NC} $0 {start|stop|restart|status|logs [api|voice|brain|learning|ea|backtest]}"
        echo ""
        echo -e "${BLUE}Commands:${NC}"
        echo "  start     - Start all Nox services"
        echo "  stop      - Stop all Nox services"
        echo "  restart   - Restart all services"
        echo "  status    - Show system status"
        echo "  logs      - Show logs (api|voice|brain|learning|ea|backtest)"
        echo ""
        echo -e "${BLUE}Services:${NC}"
        echo "  API Server     - Web interface (port 8888)"
        echo "  Voice Daemon   - Voice assistant"
        echo "  AI Brain       - Self-thinking AI"
        echo "  Self-Learning  - Continuous learning"
        echo "  EA Monitor     - EA performance tracking"
        echo "  Auto Backtest  - Automated backtesting"
        exit 1
        ;;
esac
