"""
Nox v2 - JARVIS-style voice assistant
Speech-to-text: faster-whisper (local, free)
Text-to-speech: pyttsx3 (local, free)
AI Brain: Ollama (local, free)
"""

import sys
import os
import queue
import threading
import json
import subprocess
import re
import webbrowser
import time
from datetime import datetime, timedelta
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
import pyttsx3
import requests
sys.path.insert(0, os.path.dirname(__file__))
import ea_monitor

# ── Config ──────────────────────────────────────────────────────────────────
SAMPLE_RATE = 16000
BLOCK_DURATION = 0.5
SILENCE_THRESHOLD = 0.01
SILENCE_LIMIT = 1.5
WAKE_WORD = "nox"
MODEL_SIZE = "base"
OLLAMA_MODEL = "qwen2.5:7b"  # faster for voice
OLLAMA_URL = "http://localhost:11434/api/chat"
MAX_HISTORY = 10
MAX_RESPONSE_LENGTH = 300  # characters, for voice brevity

# ── State ───────────────────────────────────────────────────────────────────
audio_queue = queue.Queue()
is_speaking = False
conversation_history = []
reminders = []
nox_active = True  # False = sleeping, waiting for wake word

# ── System Prompt ───────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are Nox, a JARVIS-style AI assistant for AJ. You are concise, direct, and slightly witty.

RULES:
- Keep responses SHORT (1-3 sentences for voice)
- Be helpful and efficient
- Don't use markdown, asterisks, or formatting — just natural speech
- If you don't know something, say so briefly
- You run locally on AJ's Mac — you can open apps, control volume, take screenshots, browse files

ABOUT AJ:
- DJ/music producer and SMC/ICT trader
- Gothic aesthetic, loves dark themes
- Has projects: DARKWAVE (beat marketplace), AI Hedge Fund (trading), YouTube music uploader
- Also a hacker — comfortable with security tools
- Prefers action over explanation

You can execute these commands by responding with JSON:
{"action": "open", "app": "AppName"}
{"action": "screenshot"}
{"action": "clipboard"}
{"action": "search", "query": "search terms"}
{"action": "url", "url": "https://..."}
{"action": "reminder", "time": "5m", "text": "do something"}
{"action": "shell", "command": "ls -la"}
{"action": "volume", "level": 50}
{"action": "mute"}
{"action": "unmute"}

For normal conversation, just reply as text. Only use JSON for actions."""

# ── TTS Engine ──────────────────────────────────────────────────────────────
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 185)
tts_engine.setProperty('volume', 0.9)

voices = tts_engine.getProperty('voices')
for v in voices:
    if 'samantha' in v.name.lower():
        tts_engine.setProperty('voice', v.id)
        break

def speak(text):
    """Speak text aloud."""
    global is_speaking
    is_speaking = True
    # Clean up text for speech
    text = text.replace('*', '').replace('_', '').replace('#', '')
    text = re.sub(r'https?://\S+', '', text)  # remove URLs from speech
    text = text.strip()
    if text:
        print(f"\n🗣️  Nox: {text}")
        tts_engine.say(text)
        tts_engine.runAndWait()
    is_speaking = False

# ── Whisper Model ───────────────────────────────────────────────────────────
print(f"Loading Whisper model ({MODEL_SIZE})...")
whisper_model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
print("Model loaded.")

# ── Audio Callback ──────────────────────────────────────────────────────────
def audio_callback(indata, frames, time_info, status):
    if status:
        print(f"Audio: {status}", file=sys.stderr)
    audio_queue.put(indata.copy())

# ── Speech Recognition ──────────────────────────────────────────────────────
def listen_and_transcribe():
    """Listen for audio and return transcribed text."""
    audio_buffer = []
    silence_counter = 0
    is_recording = False

    while True:
        try:
            data = audio_queue.get(timeout=0.1)
        except queue.Empty:
            continue

        if is_speaking:
            audio_buffer = []
            silence_counter = 0
            is_recording = False
            continue

        audio_chunk = data.flatten()
        amplitude = np.abs(audio_chunk).mean()

        if amplitude > SILENCE_THRESHOLD:
            is_recording = True
            silence_counter = 0
            audio_buffer.append(audio_chunk)
        elif is_recording:
            silence_counter += BLOCK_DURATION
            audio_buffer.append(audio_chunk)

        if is_recording and silence_counter >= SILENCE_LIMIT:
            if audio_buffer:
                audio = np.concatenate(audio_buffer)
                audio_buffer = []
                silence_counter = 0
                is_recording = False

                segments, info = whisper_model.transcribe(audio, beam_size=5, language=None)
                text = " ".join(seg.text for seg in segments).strip()
                if text:
                    return text.lower()

# ── System Actions ──────────────────────────────────────────────────────────
def take_screenshot():
    path = os.path.expanduser(f"~/Desktop/screenshot_{int(time.time())}.png")
    subprocess.run(["screencapture", "-x", path])
    return f"Screenshot saved to Desktop."

def get_clipboard():
    result = subprocess.run(["pbpaste"], capture_output=True, text=True)
    return result.stdout.strip()[:200] if result.stdout else "Clipboard is empty."

def open_url(url):
    webbrowser.open(url)
    return f"Opening {url}."

def search_web(query):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching for {query}."

def set_volume(level):
    subprocess.run(["osascript", "-e", f"set volume output volume {level}"])
    return f"Volume set to {level}."

def mute():
    subprocess.run(["osascript", "-e", "set volume output muted true"])
    return "Muted."

def unmute():
    subprocess.run(["osascript", "-e", "set volume output muted false"])
    return "Unmuted."

import shlex

def run_shell(command):
    """Run a safe shell command and return output."""
    SAFE_COMMANDS = ['ls', 'pwd', 'whoami', 'date', 'uptime', 'df', 'du', 'top',
                     'ps', 'ifconfig', 'ping', 'traceroute', 'nslookup', 'dig',
                     'nmap', 'curl', 'wget', 'git', 'python3', 'node', 'npm']
    parts = shlex.split(command)
    if not parts:
        return "Empty command."
    cmd_base = parts[0]
    if cmd_base not in SAFE_COMMANDS:
        return f"Command {cmd_base} not in allowed list."
    try:
        result = subprocess.run(parts, capture_output=True, text=True, timeout=10)
        output = result.stdout + result.stderr
        return output[:500] if output else "No output."
    except subprocess.TimeoutExpired:
        return "Command timed out."
    except Exception as e:
        return f"Error: {e}"

def schedule_reminder(time_str, text):
    """Parse time string and schedule a reminder."""
    # Parse "5m", "1h", "30s" etc.
    match = re.match(r'(\d+)(s|m|h)', time_str)
    if not match:
        return "Couldn't parse time. Use like '5m', '1h', '30s'."
    amount = int(match.group(1))
    unit = match.group(2)
    seconds = amount * {'s': 1, 'm': 60, 'h': 3600}[unit]

    def remind():
        time.sleep(seconds)
        speak(f"Reminder: {text}")

    threading.Thread(target=remind, daemon=True).start()
    return f"Reminder set for {time_str}: {text}"

def execute_action(action_data):
    """Execute an action from the AI response."""
    action = action_data.get("action")

    if action == "open":
        app = action_data.get("app", "")
        try:
            subprocess.Popen(["open", "-a", app])
            return f"Opening {app}."
        except:
            return f"Couldn't find {app}."

    elif action == "screenshot":
        return take_screenshot()

    elif action == "clipboard":
        return get_clipboard()

    elif action == "search":
        return search_web(action_data.get("query", ""))

    elif action == "url":
        return open_url(action_data.get("url", ""))

    elif action == "reminder":
        return schedule_reminder(action_data.get("time", "5m"), action_data.get("text", ""))

    elif action == "shell":
        return run_shell(action_data.get("command", ""))

    elif action == "volume":
        return set_volume(action_data.get("level", 50))

    elif action == "mute":
        return mute()

    elif action == "unmute":
        return unmute()

    return None

# ── Ollama AI ───────────────────────────────────────────────────────────────
def ask_ai(prompt):
    """Send prompt to Ollama and get response."""
    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for entry in conversation_history[-MAX_HISTORY:]:
            messages.append({"role": "user", "content": entry["user"]})
            messages.append({"role": "assistant", "content": entry["nox"]})
        messages.append({"role": "user", "content": prompt})

        response = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.5, "num_predict": 100}
        }, timeout=30)

        if response.status_code == 200:
            raw = response.json()["message"]["content"].strip()

            # Check if response contains an action (JSON)
            json_match = re.search(r'\{[^{}]*"action"[^{}]*\}', raw)
            if json_match:
                try:
                    action_data = json.loads(json_match.group())
                    result = execute_action(action_data)
                    # Get a natural language response too
                    clean = re.sub(r'\{[^{}]*"action"[^{}]*\}', '', raw).strip()
                    if clean:
                        return clean
                    return result
                except json.JSONDecodeError:
                    pass

            # Truncate long responses for voice
            if len(raw) > MAX_RESPONSE_LENGTH:
                # Try to cut at sentence boundary
                sentences = raw.split('. ')
                result = []
                length = 0
                for s in sentences:
                    if length + len(s) > MAX_RESPONSE_LENGTH:
                        break
                    result.append(s)
                    length += len(s) + 2
                raw = '. '.join(result) + '.'

            return raw
        else:
            return "AI connection failed."
    except requests.exceptions.Timeout:
        return "Thinking took too long."
    except Exception as e:
        return f"AI error: {str(e)[:100]}"

# ── Command Processing ──────────────────────────────────────────────────────
def process_command(text):
    """Process voice commands and return response."""
    global nox_active
    text = text.lower().strip()

    # Remove wake word
    if text.startswith(WAKE_WORD):
        text = text[len(WAKE_WORD):].strip()
        nox_active = True

    if not text:
        return None

    # Quick local commands (no AI needed, instant response)
    if any(w in text for w in ["hello", "hi", "hey", "what's up", "whats up"]):
        return "Hey AJ. What do you need?"

    if text in ["time", "what time", "what time is it", "whats the time"]:
        return f"It's {datetime.now().strftime('%I:%M %p')}."

    if text in ["date", "what day", "today", "whats today"]:
        return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."

    if "screenshot" in text or "screen capture" in text:
        return take_screenshot()

    if "clipboard" in text or "paste" in text:
        return get_clipboard()

    if "mute" in text and "unmute" not in text:
        return mute()

    if "unmute" in text:
        return unmute()

    if "volume up" in text or "louder" in text:
        subprocess.run(["osascript", "-e", "set volume output volume (output volume of (get volume settings) + 10)"])
        return "Volume up."

    if "volume down" in text or "quieter" in text:
        subprocess.run(["osascript", "-e", "set volume output volume (output volume of (get volume settings) - 10)"])
        return "Volume down."

    if "open" in text:
        app = text.replace("open", "").strip()
        if app:
            try:
                subprocess.Popen(["open", "-a", app])
                return f"Opening {app}."
            except:
                return f"Couldn't find {app}."

    if "quit" in text or "exit" in text or "stop" in text or "shut down" in text:
        return "__QUIT__"

    if "sleep" in text or "go to sleep" in text:
        nox_active = False
        return "Going to sleep. Say 'Nox' to wake me."

    if "who are you" in text or "your name" in text:
        return "I'm Nox. Your personal AI assistant."

    # EA monitoring
    if any(w in text for w in ["expert advisor", "expert advisors", "ea", "eas", "trading bot", "trading bots"]):
        if "list" in text or "show" in text or "what" in text or "how many" in text:
            return ea_monitor.format_status_for_voice()
        if "status" in text or "running" in text or "active" in text:
            return ea_monitor.format_status_for_voice()

    # AI handles everything else
    return ask_ai(text)

# ── Main Loop ───────────────────────────────────────────────────────────────
def main():
    global nox_active
    print("\n" + "="*50)
    print("  NOX v2 - Voice Assistant")
    print("  AI Brain: " + OLLAMA_MODEL)
    print("  Say 'Nox' to activate")
    print("  Ctrl+C to exit")
    print("="*50 + "\n")

    speak("Nox online. Brain loaded. Ready.")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype='float32',
        blocksize=int(SAMPLE_RATE * BLOCK_DURATION),
        callback=audio_callback
    ):
        while True:
            try:
                text = listen_and_transcribe()
                if not text:
                    continue

                print(f"\n🎤 You: {text}")

                # Always check for wake word
                if WAKE_WORD in text:
                    nox_active = True
                    # Remove wake word and process remaining
                    text = text.replace(WAKE_WORD, "").strip()
                    if not text:
                        speak("Yes?")
                        continue

                # If sleeping, ignore non-wake-word input
                if not nox_active:
                    continue

                response = process_command(text)

                if response == "__QUIT__":
                    speak("Shutting down. Later.")
                    break

                if response:
                    speak(response)
                    conversation_history.append({"user": text, "nox": response})

            except KeyboardInterrupt:
                print("\n\nShutting down Nox...")
                break
            except Exception as e:
                print(f"Error: {e}")
                continue

if __name__ == "__main__":
    main()
