"""
Nox API Server - Full backend for all features
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import time
import subprocess
import psutil
import requests
import shlex
import re
from datetime import datetime, timedelta
from pathlib import Path

app = Flask(__name__, static_folder='web')
CORS(app)

# ── Security: allowed model list ──
ALLOWED_MODELS = {'qwen2.5:3b', 'qwen2.5:3b-64k', 'llama3.2:latest', 'dolphin-phi', 'dolphin-llama3:8b',
                  'dolphin-mistral:7b', 'gemma3:4b', 'nox:latest', 'wizard-vicuna-uncensored:13b',
                  'nox-secure-llama3.2', 'nox-secure-dolphin', 'nox-secure-qwen'}

def sanitize_input(text, max_len=1000):
    """Strip shell metacharacters and limit length."""
    if not text:
        return ''
    text = text[:max_len]
    # Remove shell metacharacters
    text = re.sub(r'[;&|`$\\]', '', text)
    return text

def safe_model(model_name):
    """Validate model name against allowlist."""
    return model_name if model_name in ALLOWED_MODELS else 'qwen2.5:3b'

# ── Data directories ──
DATA_DIR = Path.home() / '.nox'
DATA_DIR.mkdir(exist_ok=True)
NOTES_FILE = DATA_DIR / 'notes.json'
TODOS_FILE = DATA_DIR / 'todos.json'
REMINDERS_FILE = DATA_DIR / 'reminders.json'
SETTINGS_FILE = DATA_DIR / 'settings.json'
HISTORY_FILE = DATA_DIR / 'history.json'
ALERTS_FILE = DATA_DIR / 'alerts.json'

def load_json(f, default=None):
    if default is None: default = []
    try:
        return json.loads(f.read_text()) if f.exists() else default
    except:
        return default

def save_json(f, data):
    f.write_text(json.dumps(data, indent=2))

# ── Serve frontend ──
@app.route('/')
def index():
    return send_from_directory('web', 'index.html')

@app.route('/mobile.html')
def mobile():
    return send_from_directory('web', 'mobile.html')

@app.route('/checklist-free-ai.html')
def checklist_free_ai():
    return send_from_directory('web', 'checklist-free-ai.html')

@app.route('/checklist-status.html')
def checklist_status():
    return send_from_directory('web', 'checklist-status.html')

@app.route('/soul')
def soul():
    return send_from_directory('web', 'soul.html')

@app.route('/soul/suicide-depression')
def suicide_depression():
    return send_from_directory('web', 'suicide-depression.html')

@app.route('/checklist')
def checklist():
    return send_from_directory('web', 'checklist-private-search.html')

@app.route('/checklist/build')
def checklist_build():
    return send_from_directory('web', 'checklist-build-search.html')

@app.route('/checklist/free-ai')
def checklist_free_ai_alt():
    return send_from_directory('web', 'checklist-free-ai.html')

# ── System ──
@app.route('/api/system')
def system_info():
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    battery = psutil.sensors_battery()
    net = psutil.net_io_counters()

    return jsonify({
        'cpu': cpu,
        'memory': {'used': mem.used, 'total': mem.total, 'percent': mem.percent},
        'disk': {'used': disk.used, 'total': disk.total, 'percent': disk.percent},
        'battery': {'percent': battery.percent, 'charging': battery.power_plugged} if battery else None,
        'network': {'sent': net.bytes_sent, 'recv': net.bytes_recv},
        'uptime': time.time() - psutil.boot_time(),
        'time': datetime.now().strftime('%I:%M %p'),
        'date': datetime.now().strftime('%A, %B %d, %Y')
    })

# ── Processes ──
@app.route('/api/processes')
def processes():
    procs = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = p.info
            if info['cpu_percent'] > 0 or info['memory_percent'] > 0:
                procs.append(info)
        except:
            pass
    procs.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
    return jsonify(procs[:20])

# ── Notes ──
@app.route('/api/notes', methods=['GET', 'POST'])
def notes():
    if request.method == 'POST':
        data = request.json
        notes = load_json(NOTES_FILE)
        note = {
            'id': int(time.time() * 1000),
            'title': data.get('title', 'Untitled'),
            'content': data.get('content', ''),
            'created': datetime.now().isoformat(),
            'tags': data.get('tags', [])
        }
        notes.append(note)
        save_json(NOTES_FILE, notes)
        return jsonify(note)
    return jsonify(load_json(NOTES_FILE))

@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    notes = load_json(NOTES_FILE)
    notes = [n for n in notes if n['id'] != note_id]
    save_json(NOTES_FILE, notes)
    return jsonify({'ok': True})

# ── Todos ──
@app.route('/api/todos', methods=['GET', 'POST'])
def todos():
    if request.method == 'POST':
        data = request.json
        todos = load_json(TODOS_FILE)
        todo = {
            'id': int(time.time() * 1000),
            'text': data.get('text', ''),
            'done': False,
            'created': datetime.now().isoformat()
        }
        todos.append(todo)
        save_json(TODOS_FILE, todos)
        return jsonify(todo)
    return jsonify(load_json(TODOS_FILE))

@app.route('/api/todos/<int:todo_id>', methods=['PUT', 'DELETE'])
def update_todo(todo_id):
    todos = load_json(TODOS_FILE)
    if request.method == 'DELETE':
        todos = [t for t in todos if t['id'] != todo_id]
    else:
        for t in todos:
            if t['id'] == todo_id:
                t['done'] = not t.get('done', False)
    save_json(TODOS_FILE, todos)
    return jsonify({'ok': True})

# ── Reminders ──
@app.route('/api/reminders', methods=['GET', 'POST'])
def reminders():
    if request.method == 'POST':
        data = request.json
        reminders = load_json(REMINDERS_FILE)
        reminder = {
            'id': int(time.time() * 1000),
            'text': data.get('text', ''),
            'time': data.get('time', ''),
            'done': False,
            'created': datetime.now().isoformat()
        }
        reminders.append(reminder)
        save_json(REMINDERS_FILE, reminders)
        return jsonify(reminder)
    return jsonify(load_json(REMINDERS_FILE))

# ── Price Alerts ──
@app.route('/api/alerts', methods=['GET', 'POST'])
def alerts():
    if request.method == 'POST':
        data = request.json
        alerts = load_json(ALERTS_FILE)
        alert = {
            'id': int(time.time() * 1000),
            'symbol': data.get('symbol', ''),
            'price': data.get('price', 0),
            'condition': data.get('condition', 'above'),
            'active': True,
            'created': datetime.now().isoformat()
        }
        alerts.append(alert)
        save_json(ALERTS_FILE, alerts)
        return jsonify(alert)
    return jsonify(load_json(ALERTS_FILE))

@app.route('/api/alerts/<int:alert_id>', methods=['DELETE'])
def delete_alert(alert_id):
    alerts = load_json(ALERTS_FILE)
    alerts = [a for a in alerts if a['id'] != alert_id]
    save_json(ALERTS_FILE, alerts)
    return jsonify({'ok': True})

# ── Web Search ──
@app.route('/api/search')
def search():
    q = request.args.get('q', '')
    if not q:
        return jsonify([])
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(q, max_results=5))
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)})

# ── EA Monitor ──
@app.route('/api/eas')
def eas():
    mt5_base = Path.home() / "Library/Application Support/CrossOver/Bottles/MT5/drive_c/Program Files/MetaTrader 5 IC Markets Global"
    experts_dir = mt5_base / "MQL5/Experts"
    eas = []
    if experts_dir.exists():
        for root, dirs, files in os.walk(experts_dir):
            for f in files:
                if f.endswith(('.ex5', '.ex4')):
                    eas.append({
                        'name': f.replace('.ex5', '').replace('.ex4', ''),
                        'platform': 'MT5' if 'MT5' in str(root) else 'MT4',
                        'path': os.path.join(root, f)
                    })
    return jsonify(eas)

# ── Command History ──
@app.route('/api/history', methods=['GET', 'POST'])
def history():
    if request.method == 'POST':
        data = request.json
        h = load_json(HISTORY_FILE)
        h.append({
            'command': data.get('command', ''),
            'response': data.get('response', ''),
            'timestamp': datetime.now().isoformat()
        })
        # Keep last 100
        save_json(HISTORY_FILE, h[-100:])
        return jsonify({'ok': True})
    return jsonify(load_json(HISTORY_FILE))

# ── Settings ──
@app.route('/api/settings', methods=['GET', 'POST'])
def settings():
    default = {
        'model': 'dolphin-phi',
        'voice_enabled': False,
        'theme': 'dark',
        'animations': True
    }
    ALLOWED_SETTINGS_KEYS = {'model', 'voice_enabled', 'theme', 'animations'}
    if request.method == 'POST':
        data = request.json
        # Only allow known settings keys
        filtered = {k: v for k, v in data.items() if k in ALLOWED_SETTINGS_KEYS}
        if 'model' in filtered:
            filtered['model'] = safe_model(filtered['model'])
        current = load_json(SETTINGS_FILE, default)
        current.update(filtered)
        save_json(SETTINGS_FILE, current)
        return jsonify(current)
    return jsonify(load_json(SETTINGS_FILE, default))

# ── Shell Commands (FIXED: no shell=True, uses shlex.split) ──
@app.route('/api/shell', methods=['POST'])
def shell():
    cmd = request.json.get('command', '')
    SAFE = ['ls', 'pwd', 'whoami', 'date', 'uptime', 'df', 'du', 'ps',
            'ping', 'traceroute', 'nslookup',
            'python3', 'node', 'npm', 'cat', 'head', 'tail', 'wc', 'grep']
    if not cmd:
        return jsonify({'error': 'No command provided'})
    # Use shlex to safely parse — prevents injection via ; && |
    parts = shlex.split(cmd)
    if not parts:
        return jsonify({'error': 'Empty command'})
    base = parts[0]
    if base not in SAFE:
        return jsonify({'error': f'Command {base} not allowed'})
    try:
        result = subprocess.run(parts, capture_output=True, text=True, timeout=10)
        return jsonify({'stdout': result.stdout, 'stderr': result.stderr})
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Screenshot ──
@app.route('/api/screenshot')
def screenshot():
    path = os.path.expanduser(f"~/Desktop/screenshot_{int(time.time())}.png")
    subprocess.run(["screencapture", "-x", path])
    return jsonify({'path': path})

# ── Clipboard ──
@app.route('/api/clipboard')
def clipboard():
    result = subprocess.run(["pbpaste"], capture_output=True, text=True)
    return jsonify({'content': result.stdout.strip()})

# ── Volume ──
@app.route('/api/volume', methods=['POST'])
def volume():
    level = request.json.get('level')
    if level is not None:
        subprocess.run(["osascript", "-e", f"set volume output volume {level}"])
    else:
        result = subprocess.run(["osascript", "-e", "output volume of (get volume settings)"], capture_output=True, text=True)
        return jsonify({'volume': int(result.stdout.strip())})
    return jsonify({'ok': True})

# ── Open App (FIXED: whitelist app names) ──
ALLOWED_APPS = {'Safari', 'Firefox', 'Chrome', 'VS Code', 'Terminal', 'Finder',
                'Spotify', 'Discord', 'Telegram', 'TextEdit', 'Calculator',
                'Activity Monitor', 'System Settings', 'CrossOver'}

@app.route('/api/open', methods=['POST'])
def open_app():
    app_name = request.json.get('app', '')
    # Sanitize: only allow alphanumeric, spaces, hyphens
    app_name = re.sub(r'[^a-zA-Z0-9\s\-]', '', app_name).strip()
    if app_name not in ALLOWED_APPS:
        return jsonify({'error': f'App not allowed: {app_name}'})
    try:
        subprocess.Popen(["open", "-a", app_name])
        return jsonify({'ok': True})
    except:
        return jsonify({'error': f'App {app_name} not found'})

# ── Ollama Chat ──
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    messages = data.get('messages', [])
    model = data.get('model', 'qwen2.5:3b')

    try:
        r = requests.post('http://127.0.0.1:11434/api/chat', json={
            'model': model,
            'messages': messages,
            'stream': False,
            'options': {'temperature': 0.5, 'num_predict': 200}
        }, timeout=30)
        return jsonify(r.json())
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Models ──
@app.route('/api/models')
def models():
    try:
        r = requests.get('http://127.0.0.1:11434/api/tags')
        data = r.json()
        # Add model categories
        model_map = {
            'qwen2.5:3b': {'category': 'fast', 'desc': 'Fast responses'},
            'qwen2.5:7b': {'category': 'balanced', 'desc': 'Balanced speed/quality'},
            'qwen2.5:14b': {'category': 'smart', 'desc': 'Best quality'},
            'deepseek-r1:14b': {'category': 'reasoning', 'desc': 'Deep reasoning'},
            'mistral': {'category': 'coding', 'desc': 'Best for code'},
            'llama3.2': {'category': 'creative', 'desc': 'Creative writing'},
            'gemma3:4b': {'category': 'google', 'desc': 'Google model'},
            'dolphin3': {'category': 'uncensored', 'desc': 'No filters'},
        }
        for m in data.get('models', []):
            name = m.get('name', '')
            if name in model_map:
                m.update(model_map[name])
        return jsonify(data)
    except:
        return jsonify({'models': []})

# ── YouTube Download ──
@app.route('/api/youtube/download', methods=['POST'])
def youtube_download():
    url = request.json.get('url', '')
    format_type = request.json.get('format', 'audio')  # audio or video
    if not url:
        return jsonify({'error': 'No URL provided'})
    # Validate URL — prevent command injection
    if not re.match(r'^https?://(www\.)?(youtube\.com|youtu\.be)/', url):
        return jsonify({'error': 'Invalid YouTube URL'})
    try:
        output_dir = os.path.expanduser('~/Downloads')
        template = os.path.join(output_dir, '%(title)s.%(ext)s')
        if format_type == 'audio':
            cmd = ['yt-dlp', '-x', '--audio-format', 'mp3', '-o', template, url]
        else:
            cmd = ['yt-dlp', '-f', 'bestvideo[height<=1080]+bestaudio/best[height<=1080]', '-o', template, url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        return jsonify({'stdout': result.stdout, 'stderr': result.stderr})
    except Exception as e:
        return jsonify({'error': str(e)})

# ── YouTube Info ──
@app.route('/api/youtube/info')
def youtube_info():
    url = request.args.get('url', '')
    if not url:
        return jsonify({'error': 'No URL provided'})
    # Validate URL format — prevent command injection
    if not re.match(r'^https?://(www\.)?(youtube\.com|youtu\.be)/', url):
        return jsonify({'error': 'Invalid YouTube URL'})
    try:
        result = subprocess.run(['yt-dlp', '--dump-json', url], capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)
            return jsonify({
                'title': data.get('title', ''),
                'duration': data.get('duration', 0),
                'uploader': data.get('uploader', ''),
                'view_count': data.get('view_count', 0),
                'description': data.get('description', '')[:500]
            })
        return jsonify({'error': 'Failed to get info'})
    except Exception as e:
        return jsonify({'error': str(e)})

# ── SearXNG Search ──
@app.route('/api/searxng')
def searxng_search():
    q = request.args.get('q', '')
    if not q:
        return jsonify([])
    try:
        r = requests.get(f'http://localhost:8889/search?q={q}&format=json', timeout=10)
        return jsonify(r.json().get('results', [])[:10])
    except Exception as e:
        return jsonify({'error': str(e)})

# ── TTS ──
@app.route('/api/tts', methods=['POST'])
def text_to_speech():
    text = request.json.get('text', '')
    engine = request.json.get('engine', 'pyttsx3')
    if not text:
        return jsonify({'error': 'No text provided'})
    try:
        if engine == 'coqui':
            # Use Coqui TTS — FIXED: use json.dumps for safe escaping
            import tempfile
            output = tempfile.mktemp(suffix='.wav')
            safe_text = json.dumps(text)  # Proper JSON escaping prevents injection
            result = subprocess.run(
                ['python3', '-c', f'''
from TTS.api import TTS
tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", progress_bar=False)
tts.tts_to_file(text={safe_text}, file_path={json.dumps(output)})
'''],
                capture_output=True, text=True, timeout=60
            )
            if os.path.exists(output):
                return jsonify({'audio': output, 'engine': 'coqui'})
        # Fallback to pyttsx3
        return jsonify({'engine': 'pyttsx3', 'text': text})
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Health Check ──
@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'service': 'nox-api', 'time': datetime.now().isoformat()})

# ── API Status ──
@app.route('/api/status')
def api_status():
    try:
        ollama_ok = requests.get('http://127.0.0.1:11434/api/tags', timeout=2).status_code == 200
    except:
        ollama_ok = False
    return jsonify({
        'service': 'nox-api',
        'version': '3.0',
        'status': 'running',
        'ollama': ollama_ok,
        'uptime': time.time() - psutil.boot_time(),
        'time': datetime.now().isoformat()
    })

# ── Weather ──
@app.route('/api/weather')
def weather():
    city = request.args.get('city', 'Manila')
    try:
        r = requests.get(f'https://wttr.in/{city}?format=j1', timeout=5)
        d = r.json()
        current = d['current_condition'][0]
        return jsonify({
            'city': city,
            'temp_c': current['temp_C'],
            'temp_f': current['temp_F'],
            'feels_like': current['FeelsLikeC'],
            'humidity': current['humidity'],
            'wind_kmph': current['windspeedKmph'],
            'desc': current['weatherDesc'][0]['value'],
            'icon': current['weatherCode'],
            'forecast': [{
                'date': w['date'],
                'max': w['maxtempC'],
                'min': w['mintempC'],
                'desc': w['hourly'][4]['weatherDesc'][0]['value']
            } for w in d.get('weather', [])[:3]]
        })
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Stocks ──
@app.route('/api/stocks')
def stocks():
    symbols = request.args.get('symbols', 'AAPL,GOOGL,MSFT,TSLA,AMZN').split(',')
    try:
        import yfinance as yf
        data = []
        for s in symbols:
            try:
                t = yf.Ticker(s.strip())
                info = t.fast_info
                data.append({
                    'symbol': s.strip(),
                    'price': round(info.last_price, 2) if hasattr(info, 'last_price') else 0,
                    'change': round(info.last_price - info.previous_close, 2) if hasattr(info, 'last_price') and hasattr(info, 'previous_close') else 0,
                    'change_pct': round((info.last_price - info.previous_close) / info.previous_close * 100, 2) if hasattr(info, 'last_price') and hasattr(info, 'previous_close') and info.previous_close else 0
                })
            except:
                data.append({'symbol': s.strip(), 'price': 0, 'change': 0, 'change_pct': 0})
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Crypto ──
@app.route('/api/crypto')
def crypto():
    try:
        r = requests.get('https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana,cardano,dogecoin&vs_currencies=usd&include_24hr_change=true', timeout=5)
        d = r.json()
        return jsonify([{
            'symbol': k.upper(),
            'price': v['usd'],
            'change_24h': round(v.get('usd_24h_change', 0), 2)
        } for k, v in d.items()])
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Forex ──
@app.route('/api/forex')
def forex():
    pairs = request.args.get('pairs', 'EURUSD,GBPUSD,USDJPY,XAUUSD').split(',')
    try:
        results = []
        for pair in pairs:
            try:
                # Use exchangerate-api (free)
                base = pair[:3]
                quote = pair[3:]
                r = requests.get(f'https://open.er-api.com/v6/latest/{base}', timeout=5)
                d = r.json()
                if quote in d.get('rates', {}):
                    results.append({
                        'pair': pair,
                        'rate': round(d['rates'][quote], 5),
                        'base': base,
                        'quote': quote
                    })
            except:
                results.append({'pair': pair, 'rate': 0, 'base': pair[:3], 'quote': pair[3:]})
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)})

# ── News ──
@app.route('/api/news')
def news():
    category = request.args.get('category', 'general')
    try:
        # Use Google News RSS (free, no API key)
        import xml.etree.ElementTree as ET
        r = requests.get(f'https://news.google.com/rss?hl=en&gl=US&ceid=US:en', timeout=5)
        root = ET.fromstring(r.content)
        items = []
        for item in root.findall('.//item')[:10]:
            items.append({
                'title': item.find('title').text if item.find('title') is not None else '',
                'link': item.find('link').text if item.find('link') is not None else '',
                'source': item.find('source').text if item.find('source') is not None else '',
                'pubDate': item.find('pubDate').text if item.find('pubDate') is not None else ''
            })
        return jsonify(items)
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Trending ──
@app.route('/api/trending')
def trending():
    try:
        r = requests.get('https://trends.google.com/trending/rss?geo=US', timeout=5)
        import xml.etree.ElementTree as ET
        root = ET.fromstring(r.content)
        items = []
        for item in root.findall('.//item')[:10]:
            items.append({
                'title': item.find('{http://www.google.com/trends/2010}title').text if item.find('{http://www.google.com/trends/2010}title') is not None else item.find('title').text if item.find('title') is not None else '',
                'traffic': item.find('{http://www.google.com/trends/2010}approx_traffic').text if item.find('{http://www.google.com/trends/2010}approx_traffic') is not None else ''
            })
        return jsonify(items)
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Calculator ──
@app.route('/api/calc')
def calc():
    expr = request.args.get('expr', '')
    try:
        # Safe eval for basic math
        allowed = set('0123456789+-*/.() ')
        if all(c in allowed for c in expr):
            result = eval(expr)
            return jsonify({'result': result})
        return jsonify({'error': 'Invalid expression'})
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Unit Converter ──
@app.route('/api/convert')
def convert():
    value = float(request.args.get('value', 0))
    from_unit = request.args.get('from', '')
    to_unit = request.args.get('to', '')

    conversions = {
        ('km', 'mi'): 0.621371, ('mi', 'km'): 1.60934,
        ('kg', 'lb'): 2.20462, ('lb', 'kg'): 0.453592,
        ('c', 'f'): lambda c: c * 9/5 + 32, ('f', 'c'): lambda f: (f - 32) * 5/9,
        ('m', 'ft'): 3.28084, ('ft', 'm'): 0.3048,
        ('cm', 'in'): 0.393701, ('in', 'cm'): 2.54,
        ('l', 'gal'): 0.264172, ('gal', 'l'): 3.78541,
        ('oz', 'g'): 28.3495, ('g', 'oz'): 0.035274,
    }

    key = (from_unit.lower(), to_unit.lower())
    if key in conversions:
        factor = conversions[key]
        result = factor(value) if callable(factor) else value * factor
        return jsonify({'result': round(result, 4)})
    return jsonify({'error': f'Unknown conversion: {from_unit} to {to_unit}'})

# ── Translate ──
@app.route('/api/translate')
def translate():
    text = request.args.get('text', '')
    target = request.args.get('to', 'en')
    try:
        # Use MyMemory (free)
        r = requests.get(f'https://api.mymemory.translated.net/get?q={text}&langpair=auto|{target}', timeout=5)
        d = r.json()
        return jsonify({'translated': d['responseData']['translatedText']})
    except Exception as e:
        return jsonify({'error': str(e)})

# ── Bookmarks ──
@app.route('/api/bookmarks', methods=['GET', 'POST', 'DELETE'])
def bookmarks():
    f = DATA_DIR / 'bookmarks.json'
    if request.method == 'POST':
        data = request.json
        marks = load_json(f)
        marks.append({
            'id': int(time.time() * 1000),
            'title': data.get('title', ''),
            'url': data.get('url', ''),
            'created': datetime.now().isoformat()
        })
        save_json(f, marks)
        return jsonify({'ok': True})
    if request.method == 'DELETE':
        mark_id = request.json.get('id')
        marks = load_json(f)
        marks = [m for m in marks if m['id'] != mark_id]
        save_json(f, marks)
        return jsonify({'ok': True})
    return jsonify(load_json(f))

# ── Search History ──
@app.route('/api/search-history', methods=['GET', 'POST'])
def search_history():
    f = DATA_DIR / 'search_history.json'
    if request.method == 'POST':
        data = request.json
        h = load_json(f)
        h.append({
            'query': data.get('query', ''),
            'timestamp': datetime.now().isoformat()
        })
        save_json(f, h[-50:])
        return jsonify({'ok': True})
    return jsonify(load_json(f)[-20:])

# ── Autocomplete ──
@app.route('/api/autocomplete')
def autocomplete():
    q = request.args.get('q', '')
    if len(q) < 2:
        return jsonify([])
    try:
        r = requests.get(f'https://duckduckgo.com/ac/?q={q}&type=list', timeout=3)
        return jsonify(r.json())
    except:
        return jsonify([])

# ── Sports Scores ──
@app.route('/api/sports')
def sports():
    try:
        # Use ESPN free API
        r = requests.get('https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard', timeout=5)
        d = r.json()
        games = []
        for event in d.get('events', [])[:5]:
            games.append({
                'name': event.get('name', ''),
                'status': event.get('status', {}).get('type', {}).get('description', ''),
                'score': [c.get('score', '0') for c in event.get('competitions', [{}])[0].get('competitors', [])]
            })
        return jsonify(games)
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8888, debug=False)
