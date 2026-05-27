#!/usr/bin/env python3
"""
Nox Self-Learning Engine
- Learns from user behavior
- Auto-optimizes settings
- Predicts user needs
- Self-heals system issues
- Continuous improvement loop
"""

import os
import json
import time
import datetime
import sqlite3
import hashlib
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
MEMORY_DB = NOX_DIR / "memory.db"
PATTERNS_FILE = NOX_DIR / "patterns.json"
LEARNING_LOG = NOX_DIR / "learning.log"
SETTINGS_FILE = NOX_DIR / "settings.json"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class SelfLearningEngine:
    def __init__(self):
        self.db = self.init_database()
        self.patterns = self.load_patterns()
        self.settings = self.load_settings()

    def init_database(self):
        """Initialize SQLite memory database"""
        db = sqlite3.connect(str(MEMORY_DB))
        db.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                action TEXT,
                context TEXT,
                outcome TEXT,
                success BOOLEAN,
                learning TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT,
                pattern TEXT,
                confidence REAL,
                last_seen TEXT,
                count INTEGER DEFAULT 1
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS optimizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                component TEXT,
                setting TEXT,
                old_value TEXT,
                new_value TEXT,
                improvement REAL,
                timestamp TEXT
            )
        """)
        db.commit()
        return db

    def load_patterns(self):
        """Load learned patterns"""
        if PATTERNS_FILE.exists():
            with open(PATTERNS_FILE) as f:
                return json.load(f)
        return {
            'user_schedule': {},
            'preferred_eas': {},
            'trading_times': {},
            'system_issues': {},
            'command_frequency': {}
        }

    def save_patterns(self):
        """Save learned patterns"""
        with open(PATTERNS_FILE, 'w') as f:
            json.dump(self.patterns, f, indent=2)

    def load_settings(self):
        """Load adaptive settings"""
        if SETTINGS_FILE.exists():
            with open(SETTINGS_FILE) as f:
                return json.load(f)
        return {
            'voice_speed': 1.0,
            'response_length': 'concise',
            'auto_fix': True,
            'learning_rate': 0.1,
            'confidence_threshold': 0.7
        }

    def save_settings(self):
        """Save adaptive settings"""
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(self.settings, f, indent=2)

    def learn_from_interaction(self, action, context, outcome, success):
        """Learn from user interaction"""
        timestamp = datetime.datetime.now().isoformat()

        # Extract learning
        learning = self.analyze_interaction(action, context, outcome, success)

        # Store in database
        self.db.execute("""
            INSERT INTO interactions (timestamp, action, context, outcome, success, learning)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, action, context, outcome, success, learning))

        # Update patterns
        self.update_patterns(action, context, success)

        # Optimize if needed
        if not success:
            self.suggest_optimization(action, context, outcome)

        self.db.commit()
        self.log_learning(f"Learned from: {action} | Success: {success}")

    def analyze_interaction(self, action, context, outcome, success):
        """Analyze interaction and extract learning"""
        learning_points = []

        if success:
            learning_points.append(f"Effective: {action}")
        else:
            learning_points.append(f"Failed: {action} - {outcome}")

        # Pattern detection
        if 'trade' in action.lower():
            learning_points.append("Trading action detected")

        if 'error' in outcome.lower():
            learning_points.append(f"Error pattern: {outcome[:100]}")

        return " | ".join(learning_points)

    def update_patterns(self, action, context, success):
        """Update learned patterns"""
        now = datetime.datetime.now()

        # Time-based patterns
        hour = now.hour
        if hour not in self.patterns['trading_times']:
            self.patterns['trading_times'][hour] = {'count': 0, 'success': 0}
        self.patterns['trading_times'][hour]['count'] += 1
        if success:
            self.patterns['trading_times'][hour]['success'] += 1

        # Command frequency
        if action not in self.patterns['command_frequency']:
            self.patterns['command_frequency'][action] = 0
        self.patterns['command_frequency'][action] += 1

        # EA preferences
        if 'ea' in action.lower() or 'trade' in action.lower():
            ea_name = self.extract_ea_name(context)
            if ea_name:
                if ea_name not in self.patterns['preferred_eas']:
                    self.patterns['preferred_eas'][ea_name] = {'uses': 0, 'success': 0}
                self.patterns['preferred_eas'][ea_name]['uses'] += 1
                if success:
                    self.patterns['preferred_eas'][ea_name]['success'] += 1

        self.save_patterns()

    def extract_ea_name(self, context):
        """Extract EA name from context"""
        ea_names = [
            'TrendMagnet', 'NoisyEA', 'SemiHFT', 'HedgeScalper',
            'Scalper', 'BTCScalper', 'GoldSniper', 'SimpleScalp',
            'PriceAction', 'MoneyMaker', 'PowerSession', 'Ultimate', 'OneTouch'
        ]
        for ea in ea_names:
            if ea.lower() in context.lower():
                return ea
        return None

    def suggest_optimization(self, action, context, outcome):
        """Suggest optimization based on failure"""
        suggestions = []

        if 'timeout' in outcome.lower():
            suggestions.append("Increase timeout settings")

        if 'memory' in outcome.lower():
            suggestions.append("Free memory or reduce model size")

        if 'spread' in outcome.lower():
            suggestions.append("Avoid trading during high spread periods")

        if 'margin' in outcome.lower():
            suggestions.append("Reduce lot size or add funds")

        for suggestion in suggestions:
            self.log_learning(f"Suggestion: {suggestion}")

        return suggestions

    def predict_next_action(self):
        """Predict what user might want next"""
        now = datetime.datetime.now()
        hour = now.hour

        # Check time-based patterns
        if hour in self.patterns['trading_times']:
            data = self.patterns['trading_times'][hour]
            if data['count'] > 5:
                success_rate = data['success'] / data['count']
                if success_rate > 0.6:
                    return "trade"

        # Check command frequency
        if self.patterns['command_frequency']:
            most_common = max(
                self.patterns['command_frequency'].items(),
                key=lambda x: x[1]
            )
            return most_common[0]

        return None

    def auto_optimize(self):
        """Auto-optimize settings based on learning"""
        # Optimize EA settings based on success rates
        for ea_name, data in self.patterns['preferred_eas'].items():
            if data['uses'] > 10:
                success_rate = data['success'] / data['uses']
                if success_rate < 0.4:
                    self.log_learning(f"EA {ea_name} has low success rate: {success_rate:.1%}")
                    # Could auto-adjust settings here

        # Optimize trading times
        best_hours = []
        for hour, data in self.patterns['trading_times'].items():
            if data['count'] > 5:
                success_rate = data['success'] / data['count']
                if success_rate > 0.6:
                    best_hours.append(hour)

        if best_hours:
            self.log_learning(f"Best trading hours: {best_hours}")

    def get_system_health(self):
        """Check system health and auto-fix issues"""
        issues = []

        # Check disk space
        disk_usage = os.popen("df -h / | tail -1").read().split()
        if int(disk_usage[4].replace('%', '')) > 90:
            issues.append("Disk space critical")
            self.auto_fix_disk()

        # Check memory
        memory = os.popen("vm_stat | grep 'Pages active'").read()
        if memory:
            pages = int(memory.split()[2].replace('.', ''))
            if pages > 10000000:  # ~40GB
                issues.append("High memory usage")

        # Check processes
        zombie_count = int(os.popen("ps aux | grep -c 'Z'").read().strip())
        if zombie_count > 5:
            issues.append(f"{zombie_count} zombie processes")

        return issues

    def auto_fix_disk(self):
        """Auto-fix disk space issues"""
        # Clean caches
        cache_dirs = [
            os.path.expanduser("~/Library/Caches/com.apple.Safari/"),
            os.path.expanduser("~/Library/Caches/com.google.Chrome/"),
            "/tmp/"
        ]
        for d in cache_dirs:
            try:
                for f in os.listdir(d):
                    path = os.path.join(d, f)
                    if os.path.isfile(path):
                        os.remove(path)
            except (PermissionError, FileNotFoundError):
                pass
        self.log_learning("Auto-cleaned disk caches")

    def auto_fix_memory(self):
        """Auto-fix memory issues"""
        try:
            subprocess.run(["purge"], capture_output=True, timeout=30)
            self.log_learning("Auto-purged memory")
        except Exception as e:
            self.log_learning(f"Purge failed: {e}")

    def log_learning(self, message):
        """Log learning events"""
        timestamp = datetime.datetime.now().isoformat()
        log_entry = f"[{timestamp}] {message}\n"

        with open(LEARNING_LOG, 'a') as f:
            f.write(log_entry)

        print(f"[LEARN] {message}")

    def continuous_learning_loop(self):
        """Main learning loop"""
        print(f"Self-Learning Engine started at {datetime.datetime.now()}")
        print(f"Memory DB: {MEMORY_DB}")
        print(f"Learning Log: {LEARNING_LOG}")
        print("="*60)

        while True:
            try:
                # Check system health
                issues = self.get_system_health()
                if issues:
                    self.log_learning(f"System issues: {issues}")

                # Auto-optimize
                self.auto_optimize()

                # Predict next action
                prediction = self.predict_next_action()
                if prediction:
                    self.log_learning(f"Predicted next action: {prediction}")

                # Sleep for 5 minutes
                time.sleep(300)

            except KeyboardInterrupt:
                print("\nSelf-Learning Engine stopped.")
                break
            except Exception as e:
                self.log_learning(f"Error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    engine = SelfLearningEngine()
    engine.continuous_learning_loop()
