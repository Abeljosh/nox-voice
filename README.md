# NOX - Voice Assistant

## Quick Start
- **Double-click** `Nox.command` on Desktop to run manually
- **Double-click** `Nox Control.command` on Desktop to manage the daemon

## Commands
Voice: "Nox, [command]"
- "time" / "date" — get current time/date
- "screenshot" — capture screen to Desktop
- "clipboard" — read clipboard contents
- "mute" / "unmute" / "volume up" / "volume down"
- "open [app]" — launch any application
- "sleep" — Nox goes quiet until you say "Nox"
- Ask anything — AI responds via Ollama

## Daemon Control
```bash
./noxctl.sh start    # Start background daemon
./noxctl.sh stop     # Stop daemon
./noxctl.sh restart  # Restart daemon
./noxctl.sh status   # Check if running
./noxctl.sh logs     # View live logs
```

## Files
- `nox.py` — main voice assistant
- `nox_daemon.py` — daemon wrapper
- `noxctl.sh` — control script
- `config.json` — settings
- `~/Library/LaunchAgents/com.nox.voice.plist` — macOS autostart
- `~/Library/Logs/nox/` — log files

## AI Brain
Default: `qwen2.5:14b` via Ollama
Change in `config.json` or `nox.py`

## Dependencies
- Python 3.14+
- faster-whisper
- pyttsx3
- sounddevice
- requests
- python-daemon
