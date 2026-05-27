#!/usr/bin/env python3
"""
Nox Activity Tracker - Learns everything user does
Monitors screen, apps, patterns, and learns
"""

import os
import json
import time
import datetime
import sqlite3
import subprocess
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
ACTIVITY_DB = NOX_DIR / "activity.db"
SCREENSHOTS_DIR = NOX_DIR / "screenshots"
PATTERNS_FILE = NOX_DIR / "activity_patterns.json"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)

class ActivityTracker:
    def __init__(self):
        self.db = self.init_database()
        self.patterns = self.load_patterns()

    def init_database(self):
        """Initialize activity database"""
        db = sqlite3.connect(str(ACTIVITY_DB))
        db.execute("""
            CREATE TABLE IF NOT EXISTS activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                activity_type TEXT,
                app TEXT,
                window_title TEXT,
                url TEXT,
                file_path TEXT,
                duration INTEGER,
                metadata TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS screenshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                file_path TEXT,
                description TEXT,
                ocr_text TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT,
                pattern TEXT,
                frequency INTEGER,
                last_seen TEXT,
                confidence REAL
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
            'app_usage': {},
            'websites': {},
            'files': {},
            'work_hours': {},
            'trading_times': {},
            'common_actions': {}
        }

    def save_patterns(self):
        """Save patterns"""
        with open(PATTERNS_FILE, 'w') as f:
            json.dump(self.patterns, f, indent=2)

    def get_active_app(self):
        """Get currently active application"""
        try:
            script = '''
            tell application "System Events"
                set frontApp to first application process whose frontmost is true
                set appName to name of frontApp
                set appWindow to name of front window of frontApp
                return appName & "|" & appWindow
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            if result.returncode == 0:
                parts = result.stdout.strip().split('|', 1)
                return {
                    'app': parts[0],
                    'window': parts[1] if len(parts) > 1 else ''
                }
        except:
            pass
        return {'app': 'Unknown', 'window': ''}

    def get_browser_url(self):
        """Get current browser URL"""
        try:
            script = '''
            tell application "Google Chrome"
                set currentURL to URL of active tab of front window
                return currentURL
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass
        return None

    def take_screenshot(self):
        """Take a screenshot"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screen_{timestamp}.png"
        filepath = SCREENSHOTS_DIR / filename

        subprocess.run(["screencapture", "-x", str(filepath)], timeout=10)

        if filepath.exists():
            # Store in database
            self.db.execute("""
                INSERT INTO screenshots (timestamp, file_path)
                VALUES (?, ?)
            """, (datetime.datetime.now().isoformat(), str(filepath)))
            self.db.commit()

            return str(filepath)
        return None

    def log_activity(self, activity_type, app, window='', url='', file_path='', duration=0, metadata=''):
        """Log user activity"""
        timestamp = datetime.datetime.now().isoformat()

        self.db.execute("""
            INSERT INTO activity (timestamp, activity_type, app, window_title, url, file_path, duration, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (timestamp, activity_type, app, window, url, file_path, duration, metadata))

        self.db.commit()

        # Update patterns
        self.update_patterns(app, activity_type)

    def update_patterns(self, app, activity_type):
        """Update usage patterns"""
        now = datetime.datetime.now()
        hour = now.hour

        # App usage
        if app not in self.patterns['app_usage']:
            self.patterns['app_usage'][app] = {'count': 0, 'hours': {}}
        self.patterns['app_usage'][app]['count'] += 1

        if str(hour) not in self.patterns['app_usage'][app]['hours']:
            self.patterns['app_usage'][app]['hours'][str(hour)] = 0
        self.patterns['app_usage'][app]['hours'][str(hour)] += 1

        # Work hours
        if str(hour) not in self.patterns['work_hours']:
            self.patterns['work_hours'][str(hour)] = 0
        self.patterns['work_hours'][str(hour)] += 1

        # Trading times
        if 'MetaTrader' in app or 'CrossOver' in app:
            if str(hour) not in self.patterns['trading_times']:
                self.patterns['trading_times'][str(hour)] = 0
            self.patterns['trading_times'][str(hour)] += 1

        self.save_patterns()

    def get_active_apps(self):
        """Get list of running applications"""
        try:
            script = '''
            tell application "System Events"
                set appList to name of every application process whose background only is false
                return appList
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip().split(', ')
        except:
            pass
        return []

    def analyze_patterns(self):
        """Analyze user patterns"""
        analysis = {
            'most_used_apps': [],
            'peak_hours': [],
            'trading_patterns': {},
            'work_patterns': {}
        }

        # Most used apps
        sorted_apps = sorted(
            self.patterns['app_usage'].items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )
        analysis['most_used_apps'] = [(app, data['count']) for app, data in sorted_apps[:10]]

        # Peak hours
        sorted_hours = sorted(
            self.patterns['work_hours'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        analysis['peak_hours'] = [(hour, count) for hour, count in sorted_hours[:5]]

        # Trading patterns
        analysis['trading_patterns'] = self.patterns['trading_times']

        return analysis

    def generate_report(self):
        """Generate activity report"""
        cursor = self.db.execute("SELECT COUNT(*) FROM activity")
        total_activities = cursor.fetchone()[0]

        cursor = self.db.execute("SELECT COUNT(*) FROM screenshots")
        total_screenshots = cursor.fetchone()[0]

        cursor = self.db.execute("""
            SELECT app, COUNT(*) as count
            FROM activity
            GROUP BY app
            ORDER BY count DESC
            LIMIT 10
        """)
        top_apps = cursor.fetchall()

        analysis = self.analyze_patterns()

        report = {
            'timestamp': datetime.datetime.now().isoformat(),
            'total_activities': total_activities,
            'total_screenshots': total_screenshots,
            'top_apps': top_apps,
            'peak_hours': analysis['peak_hours'],
            'trading_times': analysis['trading_patterns']
        }

        return report

    def continuous_tracking_loop(self):
        """Main tracking loop"""
        print(f"Activity Tracker started at {datetime.datetime.now()}")
        print(f"Activity DB: {ACTIVITY_DB}")
        print(f"Screenshots: {SCREENSHOTS_DIR}")
        print("=" * 60)

        last_screenshot = 0
        screenshot_interval = 30  # seconds

        while True:
            try:
                now = time.time()

                # Get active app
                active = self.get_active_app()

                # Get browser URL if in browser
                url = ''
                if 'Chrome' in active['app'] or 'Safari' in active['app']:
                    url = self.get_browser_url() or ''

                # Log activity
                self.log_activity(
                    'app_focus',
                    active['app'],
                    active['window'],
                    url
                )

                # Take screenshot periodically
                if now - last_screenshot > screenshot_interval:
                    self.take_screenshot()
                    last_screenshot = now

                # Print status every minute
                if int(now) % 60 == 0:
                    report = self.generate_report()
                    print(f"\nACTIVITY TRACKER:")
                    print(f"  Active: {active['app']}")
                    print(f"  Total Activities: {report['total_activities']}")
                    print(f"  Screenshots: {report['total_screenshots']}")
                    print(f"  Top Apps: {[a[0] for a in report['top_apps'][:3]]}")

                time.sleep(5)

            except KeyboardInterrupt:
                print("\nActivity Tracker stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(10)

if __name__ == "__main__":
    tracker = ActivityTracker()
    tracker.continuous_tracking_loop()
