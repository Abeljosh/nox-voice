#!/usr/bin/env python3
"""
Nox Trading Network - All EAs Working Together
AI-coordinated trading system
"""

import json
import time
import datetime
import sqlite3
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
NETWORK_DB = NOX_DIR / "trading_network.db"
SIGNALS_FILE = NOX_DIR / "signals.json"
COORDINATION_LOG = NOX_DIR / "coordination.log"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class TradingNetwork:
    def __init__(self):
        self.db = self.init_database()
        self.signals = self.load_signals()
        self.ea_status = {}
        self.market_state = {}

    def init_database(self):
        """Initialize trading network database"""
        db = sqlite3.connect(str(NETWORK_DB))
        db.execute("""
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ea_name TEXT,
                symbol TEXT,
                signal_type TEXT,
                direction TEXT,
                strength REAL,
                timestamp TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ea_name TEXT,
                symbol TEXT,
                direction TEXT,
                entry_price REAL,
                exit_price REAL,
                profit REAL,
                timestamp TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS coordination (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT,
                eas_involved TEXT,
                reason TEXT,
                success BOOLEAN,
                timestamp TEXT
            )
        """)
        db.commit()
        return db

    def load_signals(self):
        """Load current signals"""
        if SIGNALS_FILE.exists():
            with open(SIGNALS_FILE) as f:
                return json.load(f)
        return {
            'buy': {},
            'sell': {},
            'neutral': {}
        }

    def save_signals(self):
        """Save signals"""
        with open(SIGNALS_FILE, 'w') as f:
            json.dump(self.signals, f, indent=2)

    def register_ea(self, ea_name, symbol, timeframe, strategy):
        """Register an EA in the network"""
        self.ea_status[ea_name] = {
            'symbol': symbol,
            'timeframe': timeframe,
            'strategy': strategy,
            'status': 'active',
            'last_signal': None,
            'win_rate': 0,
            'total_trades': 0
        }

        self.log_coordination(f"Registered EA: {ea_name} ({symbol} {timeframe})")

    def broadcast_signal(self, ea_name, symbol, signal_type, direction, strength):
        """Broadcast signal to all EAs"""
        timestamp = datetime.datetime.now().isoformat()

        # Store signal
        self.db.execute("""
            INSERT INTO signals (ea_name, symbol, signal_type, direction, strength, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (ea_name, symbol, signal_type, direction, strength, timestamp))

        # Update signals
        if direction == 'buy':
            if symbol not in self.signals['buy']:
                self.signals['buy'][symbol] = []
            self.signals['buy'][symbol].append({
                'ea': ea_name,
                'strength': strength,
                'timestamp': timestamp
            })
        elif direction == 'sell':
            if symbol not in self.signals['sell']:
                self.signals['sell'][symbol] = []
            self.signals['sell'][symbol].append({
                'ea': ea_name,
                'strength': strength,
                'timestamp': timestamp
            })

        self.save_signals()
        self.db.commit()

        self.log_coordination(f"Signal: {ea_name} {direction} {symbol} (strength: {strength})")

        # Check for coordinated signals
        self.check_coordinated_signals(symbol)

    def check_coordinated_signals(self, symbol):
        """Check if multiple EAs agree on a signal"""
        buy_signals = self.signals['buy'].get(symbol, [])
        sell_signals = self.signals['sell'].get(symbol, [])

        # Count recent signals (last 5 minutes)
        recent_time = datetime.datetime.now() - datetime.timedelta(minutes=5)
        recent_buys = [s for s in buy_signals if datetime.datetime.fromisoformat(s['timestamp']) > recent_time]
        recent_sells = [s for s in sell_signals if datetime.datetime.fromisoformat(s['timestamp']) > recent_time]

        # If 3+ EAs agree, it's a strong signal
        if len(recent_buys) >= 3:
            avg_strength = sum(s['strength'] for s in recent_buys) / len(recent_buys)
            self.execute_coordinated_trade(symbol, 'buy', avg_strength, len(recent_buys))
        elif len(recent_sells) >= 3:
            avg_strength = sum(s['strength'] for s in recent_sells) / len(recent_sells)
            self.execute_coordinated_trade(symbol, 'sell', avg_strength, len(recent_sells))

    def execute_coordinated_trade(self, symbol, direction, strength, ea_count):
        """Execute a coordinated trade"""
        timestamp = datetime.datetime.now().isoformat()

        # Log coordination
        self.db.execute("""
            INSERT INTO coordination (action, eas_involved, reason, success, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, ('coordinated_trade', str(ea_count), f"{direction} {symbol} strength {strength}", True, timestamp))

        self.db.commit()

        self.log_coordination(f"COORDINATED TRADE: {direction} {symbol} (strength: {strength}, EAs: {ea_count})")

        # This would actually execute the trade via MT5
        # For now, just log it
        return True

    def get_market_state(self):
        """Get current market state"""
        # This would analyze all signals and determine market state
        return {
            'trend': 'bullish',
            'volatility': 'medium',
            'momentum': 'positive',
            'risk_level': 'low'
        }

    def optimize_network(self):
        """Optimize the trading network"""
        # Analyze EA performance
        for ea_name, status in self.ea_status.items():
            cursor = self.db.execute("""
                SELECT COUNT(*) FROM trades WHERE ea_name = ?
            """, (ea_name,))
            total_trades = cursor.fetchone()[0]

            cursor = self.db.execute("""
                SELECT COUNT(*) FROM trades WHERE ea_name = ? AND profit > 0
            """, (ea_name,))
            winning_trades = cursor.fetchone()[0]

            if total_trades > 0:
                win_rate = winning_trades / total_trades
                status['win_rate'] = win_rate
                status['total_trades'] = total_trades

                # If EA is underperforming, reduce its signal weight
                if win_rate < 0.4:
                    self.log_coordination(f"EA {ea_name} underperforming (win rate: {win_rate:.1%})")

        return True

    def log_coordination(self, message):
        """Log coordination activity"""
        timestamp = datetime.datetime.now().isoformat()
        log_entry = f"[{timestamp}] {message}\n"
        with open(COORDINATION_LOG, 'a') as f:
            f.write(log_entry)
        print(f"[NETWORK] {message}")

    def get_status(self):
        """Get network status"""
        cursor = self.db.execute("SELECT COUNT(*) FROM signals")
        total_signals = cursor.fetchone()[0]

        cursor = self.db.execute("SELECT COUNT(*) FROM trades")
        total_trades = cursor.fetchone()[0]

        cursor = self.db.execute("SELECT COUNT(*) FROM coordination")
        total_coordinations = cursor.fetchone()[0]

        return {
            'registered_eas': len(self.ea_status),
            'total_signals': total_signals,
            'total_trades': total_trades,
            'total_coordinations': total_coordinations,
            'market_state': self.get_market_state()
        }

    def continuous_network_loop(self):
        """Main network loop"""
        print(f"Trading Network started at {datetime.datetime.now()}")
        print(f"Network DB: {NETWORK_DB}")
        print(f"Signals: {SIGNALS_FILE}")
        print("=" * 60)

        # Register all EAs
        eas = [
            ("TrendMagnet_v3", "BTCUSD", "M1", "EMA_CROSS"),
            ("NoisyEA", "XAUUSD", "M1", "NOISE"),
            ("SemiHFT", "XAUUSD", "M1", "HFT"),
            ("HedgeScalper", "XAUUSD", "M1", "HEDGE"),
            ("Scalper_Dual", "XAUUSD", "H1", "SCALP"),
            ("AllPairs", "MULTI", "M5", "AUTO"),
            ("NewsHFT", "NEWS", "M1", "NEWS")
        ]

        for ea_name, symbol, tf, strategy in eas:
            self.register_ea(ea_name, symbol, tf, strategy)

        while True:
            try:
                status = self.get_status()

                print(f"\nNETWORK STATUS:")
                print(f"  Registered EAs: {status['registered_eas']}")
                print(f"  Total Signals: {status['total_signals']}")
                print(f"  Total Trades: {status['total_trades']}")
                print(f"  Coordinations: {status['total_coordinations']}")
                print(f"  Market: {status['market_state']['trend']}")
                print(f"\nNext update in 1 minute...")
                print("=" * 60)

                # Optimize network
                self.optimize_network()

                time.sleep(60)

            except KeyboardInterrupt:
                print("\nTrading Network stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(30)

if __name__ == "__main__":
    network = TradingNetwork()
    network.continuous_network_loop()
