#!/usr/bin/env python3
"""
Nox Auto-Optimizer - Always Updates Best Settings
Continuously optimizes EA settings based on performance
"""

import json
import time
import datetime
import sqlite3
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
OPTIMIZE_DB = NOX_DIR / "optimizer.db"
BEST_SETTINGS_FILE = NOX_DIR / "best_settings.json"
OPTIMIZE_LOG = NOX_DIR / "optimize.log"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class AutoOptimizer:
    def __init__(self):
        self.db = self.init_database()
        self.best_settings = self.load_best_settings()
        self.performance_history = {}

    def init_database(self):
        """Initialize optimizer database"""
        db = sqlite3.connect(str(OPTIMIZE_DB))
        db.execute("""
            CREATE TABLE IF NOT EXISTS settings_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ea_name TEXT,
                setting_name TEXT,
                old_value TEXT,
                new_value TEXT,
                reason TEXT,
                timestamp TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ea_name TEXT,
                symbol TEXT,
                win_rate REAL,
                profit_factor REAL,
                total_trades INTEGER,
                avg_profit REAL,
                timestamp TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS optimizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ea_name TEXT,
                optimization TEXT,
                improvement REAL,
                timestamp TEXT
            )
        """)
        db.commit()
        return db

    def load_best_settings(self):
        """Load current best settings"""
        if BEST_SETTINGS_FILE.exists():
            with open(BEST_SETTINGS_FILE) as f:
                return json.load(f)
        return {
            "TrendMagnet_v3": {
                "symbol": "BTCUSD",
                "timeframe": "M1",
                "ema_fast": 2,
                "ema_slow": 5,
                "tp_atr": 0.3,
                "sl_atr": 0.5,
                "risk_percent": 5.0,
                "max_positions": 5,
                "cooldown": 5,
                "partial_close": 0.6,
                "trailing_trigger": 0.25,
                "trailing_step": 0.15,
                "expected_return": "+34,712%"
            },
            "NoisyEA": {
                "symbol": "XAUUSD",
                "timeframe": "M1",
                "ema_fast": 2,
                "ema_slow": 5,
                "tp_atr": 0.3,
                "sl_atr": 0.5,
                "risk_percent": 5.0,
                "max_positions": 5,
                "cooldown": 5,
                "expected_return": "+2000%"
            },
            "SemiHFT": {
                "symbol": "XAUUSD",
                "timeframe": "M1",
                "ema_fast": 1,
                "ema_slow": 3,
                "tp_points": 80,
                "sl_points": 120,
                "risk_percent": 5.0,
                "max_positions": 5,
                "cooldown": 5,
                "expected_return": "+1500%"
            },
            "AllPairs": {
                "symbol": "MULTI",
                "timeframe": "M5",
                "ema_fast": 5,
                "ema_slow": 13,
                "tp_atr": 0.3,
                "sl_atr": 0.5,
                "risk_percent": 5.0,
                "max_positions": 5,
                "cooldown": 5,
                "expected_return": "+1000%"
            },
            "NewsHFT": {
                "symbol": "NEWS",
                "timeframe": "M1",
                "ema_fast": 3,
                "ema_slow": 8,
                "tp_atr": 0.5,
                "sl_atr": 0.8,
                "risk_percent": 3.0,
                "max_positions": 3,
                "cooldown": 30,
                "expected_return": "+800%"
            }
        }

    def save_best_settings(self):
        """Save best settings"""
        with open(BEST_SETTINGS_FILE, 'w') as f:
            json.dump(self.best_settings, f, indent=2)

    def analyze_performance(self, ea_name):
        """Analyze EA performance"""
        cursor = self.db.execute("""
            SELECT win_rate, profit_factor, total_trades, avg_profit
            FROM performance
            WHERE ea_name = ?
            ORDER BY timestamp DESC
            LIMIT 10
        """, (ea_name,))

        results = cursor.fetchall()

        if not results:
            return None

        # Calculate averages
        avg_win_rate = sum(r[0] for r in results) / len(results)
        avg_profit_factor = sum(r[1] for r in results) / len(results)
        total_trades = sum(r[2] for r in results)
        avg_profit = sum(r[3] for r in results) / len(results)

        return {
            'win_rate': avg_win_rate,
            'profit_factor': avg_profit_factor,
            'total_trades': total_trades,
            'avg_profit': avg_profit
        }

    def optimize_settings(self, ea_name, performance):
        """Optimize settings based on performance"""
        if not performance:
            return

        settings = self.best_settings.get(ea_name, {})
        changes = []

        # Optimize TP/SL based on win rate
        if performance['win_rate'] < 0.5:
            # Tighten TP
            if 'tp_atr' in settings:
                old_tp = settings['tp_atr']
                new_tp = max(old_tp * 0.9, 0.1)
                settings['tp_atr'] = new_tp
                changes.append(f"TP: {old_tp:.2f} → {new_tp:.2f}")

            # Widen SL slightly
            if 'sl_atr' in settings:
                old_sl = settings['sl_atr']
                new_sl = min(old_sl * 1.1, 1.0)
                settings['sl_atr'] = new_sl
                changes.append(f"SL: {old_sl:.2f} → {new_sl:.2f}")

        elif performance['win_rate'] > 0.7:
            # Can afford wider TP
            if 'tp_atr' in settings:
                old_tp = settings['tp_atr']
                new_tp = min(old_tp * 1.1, 1.0)
                settings['tp_atr'] = new_tp
                changes.append(f"TP: {old_tp:.2f} → {new_tp:.2f}")

        # Optimize risk based on profit factor
        if performance['profit_factor'] > 2.0:
            # Increase risk slightly
            old_risk = settings.get('risk_percent', 5.0)
            new_risk = min(old_risk * 1.1, 10.0)
            settings['risk_percent'] = new_risk
            changes.append(f"Risk: {old_risk:.1f}% → {new_risk:.1f}%")

        elif performance['profit_factor'] < 1.0:
            # Decrease risk
            old_risk = settings.get('risk_percent', 5.0)
            new_risk = max(old_risk * 0.9, 1.0)
            settings['risk_percent'] = new_risk
            changes.append(f"Risk: {old_risk:.1f}% → {new_risk:.1f}%")

        # Optimize cooldown based on trade frequency
        if performance['total_trades'] > 100:
            # Too many trades, increase cooldown
            old_cooldown = settings.get('cooldown', 5)
            new_cooldown = min(old_cooldown + 5, 60)
            settings['cooldown'] = new_cooldown
            changes.append(f"Cooldown: {old_cooldown}s → {new_cooldown}s")

        elif performance['total_trades'] < 10:
            # Too few trades, decrease cooldown
            old_cooldown = settings.get('cooldown', 5)
            new_cooldown = max(old_cooldown - 5, 1)
            settings['cooldown'] = new_cooldown
            changes.append(f"Cooldown: {old_cooldown}s → {new_cooldown}s")

        # Save changes
        if changes:
            self.best_settings[ea_name] = settings
            self.save_best_settings()

            # Log optimization
            timestamp = datetime.datetime.now().isoformat()
            for change in changes:
                self.db.execute("""
                    INSERT INTO settings_history (ea_name, setting_name, old_value, new_value, reason, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (ea_name, change.split(':')[0], change.split(':')[1].split('→')[0].strip(),
                      change.split('→')[1].strip(), 'auto_optimize', timestamp))

            self.db.commit()

            self.log_optimization(f"Optimized {ea_name}: {', '.join(changes)}")

        return changes

    def always_take_trade(self, ea_name):
        """Configure EA to always take trades"""
        settings = self.best_settings.get(ea_name, {})

        # Aggressive settings for always trading
        settings['max_positions'] = 10
        settings['cooldown'] = 1
        settings['risk_percent'] = 5.0

        # Remove all filters
        settings['use_trend_filter'] = False
        settings['use_session_filter'] = False
        settings['use_rsi_filter'] = False
        settings['adx_threshold'] = 10

        # Tight TP/SL for quick trades
        settings['tp_atr'] = 0.2
        settings['sl_atr'] = 0.3

        self.best_settings[ea_name] = settings
        self.save_best_settings()

        self.log_optimization(f"Configured {ea_name} to always take trades")

        return settings

    def update_all_eas(self):
        """Update all EAs with best settings"""
        for ea_name in self.best_settings:
            # Analyze performance
            performance = self.analyze_performance(ea_name)

            if performance:
                # Optimize based on performance
                self.optimize_settings(ea_name, performance)
            else:
                # No data yet, use aggressive settings
                self.always_take_trade(ea_name)

        return True

    def log_optimization(self, message):
        """Log optimization activity"""
        timestamp = datetime.datetime.now().isoformat()
        log_entry = f"[{timestamp}] {message}\n"
        with open(OPTIMIZE_LOG, 'a') as f:
            f.write(log_entry)
        print(f"[OPTIMIZE] {message}")

    def get_status(self):
        """Get optimizer status"""
        cursor = self.db.execute("SELECT COUNT(*) FROM settings_history")
        total_changes = cursor.fetchone()[0]

        cursor = self.db.execute("SELECT COUNT(*) FROM performance")
        total_performance = cursor.fetchone()[0]

        cursor = self.db.execute("SELECT COUNT(*) FROM optimizations")
        total_optimizations = cursor.fetchone()[0]

        return {
            'total_changes': total_changes,
            'total_performance_records': total_performance,
            'total_optimizations': total_optimizations,
            'configured_eas': len(self.best_settings)
        }

    def continuous_optimize_loop(self):
        """Main optimization loop"""
        print(f"Auto-Optimizer started at {datetime.datetime.now()}")
        print(f"Optimizer DB: {OPTIMIZE_DB}")
        print(f"Best Settings: {BEST_SETTINGS_FILE}")
        print("=" * 60)

        while True:
            try:
                # Update all EAs
                self.update_all_eas()

                status = self.get_status()

                print(f"\nOPTIMIZER STATUS:")
                print(f"  Configured EAs: {status['configured_eas']}")
                print(f"  Total Changes: {status['total_changes']}")
                print(f"  Performance Records: {status['total_performance_records']}")
                print(f"  Optimizations: {status['total_optimizations']}")
                print(f"\nNext optimization in 5 minutes...")
                print("=" * 60)

                time.sleep(300)

            except KeyboardInterrupt:
                print("\nAuto-Optimizer stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    optimizer = AutoOptimizer()
    optimizer.continuous_optimize_loop()
