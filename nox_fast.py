"""
Nox v3 - FASTEST voice assistant
Uses MLX (Apple Silicon optimized) for blazing fast AI
Falls back to Ollama when MLX unavailable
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
from datetime import datetime
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
import pyttsx3
import urllib.request

# ── Config ──────────────────────────────────────────────────────────────────
SAMPLE_RATE = 16000
BLOCK_DURATION = 0.5
SILENCE_THRESHOLD = 0.01
SILENCE_LIMIT = 1.2  # faster cutoff
WAKE_WORD = "nox"
WHISPER_MODEL = "tiny"  # fastest whisper
MAX_RESPONSE_LENGTH = 200

# ── State ───────────────────────────────────────────────────────────────────
audio_queue = queue.Queue()
is_speaking = False
conversation_history = []
nox_active = True

# ── TTS Engine (pre-initialized) ────────────────────────────────────────────
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 200)  # faster speech
tts_engine.setProperty('volume', 0.9)
voices = tts_engine.getProperty('voices')
for v in voices:
    if 'samantha' in v.name.lower():
        tts_engine.setProperty('voice', v.id)
        break

def speak(text):
    global is_speaking
    is_speaking = True
    text = text.replace('*', '').replace('_', '').strip()
    if text:
        print(f"\n🗣️  Nox: {text}")
        tts_engine.say(text)
        tts_engine.runAndWait()
    is_speaking = False

# ── AI Model (MLX preferred, Ollama fallback) ──────────────────────────────
USE_MLX = False
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "dolphin-phi"

# MLX not available on this system (no Apple MLX) - use Ollama directly
print(f"Using Ollama model: {OLLAMA_MODEL}")

# ── Whisper (tiny = fastest) ───────────────────────────────────────────────
print(f"Loading Whisper ({WHISPER_MODEL})...")
whisper = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
print("Ready.")

# ── Audio ───────────────────────────────────────────────────────────────────
def audio_callback(indata, frames, time_info, status):
    audio_queue.put(indata.copy())

def listen():
    buf = []
    silence = 0
    recording = False
    while True:
        try:
            data = audio_queue.get(timeout=0.1)
        except queue.Empty:
            continue
        if is_speaking:
            buf = []; silence = 0; recording = False
            continue
        chunk = data.flatten()
        amp = np.abs(chunk).mean()
        if amp > SILENCE_THRESHOLD:
            recording = True; silence = 0; buf.append(chunk)
        elif recording:
            silence += BLOCK_DURATION; buf.append(chunk)
        if recording and silence >= SILENCE_LIMIT:
            if buf:
                audio = np.concatenate(buf)
                buf = []; silence = 0; recording = False
                segs, _ = whisper.transcribe(audio, beam_size=1, language=None)  # beam_size=1 for speed
                text = " ".join(s.text for s in segs).strip()
                if text:
                    return text.lower()

# ── AI Brain ────────────────────────────────────────────────────────────────
SYSTEM = """You are Nox, AJ's AI assistant. Be concise, direct, slightly witty.
Keep responses 1-2 sentences. No markdown. Natural speech only.
AJ: DJ, trader (SMC/ICT), hacker, gothic aesthetic.
You can: open apps, volume, screenshot, clipboard, reminders, EA monitoring."""

def ask_ai(prompt):
    global conversation_history

    messages = [{"role": "system", "content": SYSTEM}]
    for h in conversation_history[-5:]:
        messages.append({"role": "user", "content": h["user"]})
        messages.append({"role": "assistant", "content": h["nox"]})
    messages.append({"role": "user", "content": prompt})

    try:
        if USE_MLX:
            prompt_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            response = generate(mlx_model, tokenizer, prompt=prompt_text, max_tokens=80, verbose=False)
            return response.strip()[:MAX_RESPONSE_LENGTH]
        else:
            # Ollama fallback
            payload = json.dumps({
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": {"num_predict": 80}
            }).encode()
            req = urllib.request.Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as res:
                data = json.loads(res.read())
            return data["message"]["content"].strip()[:MAX_RESPONSE_LENGTH]
    except Exception as e:
        return f"Error: {str(e)[:50]}"

# ── Commands (instant, no AI) ──────────────────────────────────────────────
def process(text):
    global nox_active
    text = text.lower().strip()

    if text.startswith(WAKE_WORD):
        text = text[len(WAKE_WORD):].strip()
        nox_active = True

    if not text:
        return None

    # Instant commands
    if any(w in text for w in ["hello", "hi", "hey"]):
        return "Hey AJ."
    if text in ["time", "what time"]:
        return f"It's {datetime.now().strftime('%I:%M %p')}."
    if text in ["date", "today", "what day"]:
        return f"{datetime.now().strftime('%A, %B %d')}."
    if "screenshot" in text:
        path = os.path.expanduser(f"~/Desktop/ss_{int(time.time())}.png")
        subprocess.run(["screencapture", "-x", path])
        return "Screenshot saved."
    if "clipboard" in text:
        r = subprocess.run(["pbpaste"], capture_output=True, text=True)
        return r.stdout.strip()[:100] if r.stdout else "Empty."
    if "mute" in text and "unmute" not in text:
        subprocess.run(["osascript", "-e", "set volume output muted true"])
        return "Muted."
    if "unmute" in text:
        subprocess.run(["osascript", "-e", "set volume output muted false"])
        return "Unmuted."
    if "volume up" in text or "louder" in text:
        subprocess.run(["osascript", "-e", "set volume output volume (output volume of (get volume settings) + 10)"])
        return "Up."
    if "volume down" in text or "quieter" in text:
        subprocess.run(["osascript", "-e", "set volume output volume (output volume of (get volume settings) - 10)"])
        return "Down."
    if "open" in text:
        app = text.replace("open", "").strip()
        ALLOWED_APPS = ['safari', 'chrome', 'firefox', 'terminal', 'finder', 'music',
                        'spotify', 'vs code', 'visual studio code', 'notes', 'calculator',
                        'messages', 'facetime', 'calendar', 'mail', 'whatsapp',
                        'telegram', 'discord', 'zoom', 'vlc', 'preview', 'system settings']
        if app and app.lower() in ALLOWED_APPS:
            try:
                subprocess.Popen(["open", "-a", app])
                return f"Opening {app}."
            except:
                return f"Can't find {app}."
        else:
            return f"Not allowed to open {app}."
    if "quit" in text or "exit" in text or "stop" in text:
        return "__QUIT__"
    if "sleep" in text:
        nox_active = False
        return "Sleeping."
    if "who are you" in text:
        return "I'm Nox."
    if any(w in text for w in ["ea", "expert advisor", "trading bot"]):
        sys.path.insert(0, os.path.dirname(__file__))
        import ea_monitor
        return ea_monitor.format_status_for_voice()

    # AI for everything else
    return ask_ai(text)

# ── Main ────────────────────────────────────────────────────────────────────
def main():
    global nox_active
    print("\n" + "="*40)
    print("  NOX v3 - FAST MODE")
    print("  MLX + tiny Whisper")
    print("  Say 'Nox' to activate")
    print("="*40 + "\n")

    speak("Nox ready.")

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='float32',
                        blocksize=int(SAMPLE_RATE * BLOCK_DURATION), callback=audio_callback):
        while True:
            try:
                text = listen()
                if not text:
                    continue
                print(f"\n🎤 You: {text}")

                if WAKE_WORD in text:
                    nox_active = True
                    text = text.replace(WAKE_WORD, "").strip()
                    if not text:
                        speak("Yes?")
                        continue

                if not nox_active:
                    continue

                resp = process(text)
                if resp == "__QUIT__":
                    speak("Later.")
                    break
                if resp:
                    speak(resp)
                    conversation_history.append({"user": text, "nox": resp})
                    if len(conversation_history) > 10:
                        conversation_history.pop(0)

            except KeyboardInterrupt:
                print("\nBye.")
                break
            except Exception as e:
                print(f"Err: {e}")

if __name__ == "__main__":
    main()
