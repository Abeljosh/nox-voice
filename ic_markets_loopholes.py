#!/usr/bin/env python3
"""
IC Markets Loopholes & Advantages
Legal ways to maximize profits
"""

import json
import time
import datetime
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
LOOPHOLES_FILE = NOX_DIR / "ic_loopholes.json"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class ICMarketsLoopholes:
    def __init__(self):
        self.loopholes = self.load_loopholes()

    def load_loopholes(self):
        """Load IC Markets loopholes"""
        if LOOPHOLES_FILE.exists():
            with open(LOOPHOLES_FILE) as f:
                return json.load(f)
        return {
            "account_types": {
                "raw_spread": {
                    "description": "Raw Spread account has lowest spreads",
                    "advantage": "0.0 pip spreads on majors",
                    "commission": "$3.50 per lot per side",
                    "best_for": "Scalping, HFT",
                    "loophole": "Use Raw Spread for all trades - lower total cost"
                },
                "standard": {
                    "description": "Standard account has no commission",
                    "advantage": "No commission, wider spreads",
                    "best_for": "Swing trading",
                    "loophole": "Use for long-term trades only"
                }
            },
            "leverage": {
                "max_leverage": "1:500",
                "advantage": "Control large positions with small capital",
                "loophole": "Use maximum leverage for small accounts",
                "risk": "Higher leverage = higher risk",
                "strategy": "Start with 1:100, increase as profits grow"
            },
            "spreads": {
                "eurusd": "0.0 pips (Raw Spread)",
                "gbpusd": "0.0 pips (Raw Spread)",
                "xauusd": "0.0 pips (Raw Spread)",
                "btcusd": "0.0 pips (Raw Spread)",
                "loophole": "Trade during low-spread hours (London/NY overlap)"
            },
            "execution": {
                "type": "ECN",
                "speed": "Fast execution",
                "loophole": "Use market orders for instant fills",
                "slippage": "Minimal on liquid pairs"
            },
            "trading_hours": {
                "forex": "24/5",
                "crypto": "24/7",
                "metals": "24/5",
                "indices": "Market hours",
                "loophole": "Trade crypto 24/7 for constant opportunities"
            },
            "swap_rates": {
                "description": "Swap rates for holding positions overnight",
                "loophole": "Avoid holding positions overnight to save on swaps",
                "exception": "Some pairs have positive swaps - collect them"
            },
            "margin_requirements": {
                "xauusd": "$5 per 0.01 lot",
                "btcusd": "$3 per 0.01 lot",
                "eurusd": "$1 per 0.01 lot",
                "loophole": "Trade pairs with lowest margin requirements"
            },
            "deposit_withdrawal": {
                "methods": ["Bank Wire", "Credit Card", "Skrill", "Neteller", "Crypto"],
                "speed": "Instant deposits, fast withdrawals",
                "loophole": "Use crypto for fastest deposits"
            },
            "bonuses": {
                "note": "IC Markets doesn't offer bonuses",
                "loophole": "Focus on trading profits, not bonuses"
            },
            "hidden_advantages": {
                "1": {
                    "name": "No Minimum Stop Loss",
                    "description": "No minimum distance for stop loss",
                    "loophole": "Use ultra-tight stop losses for scalping"
                },
                "2": {
                    "name": "No Maximum Take Profit",
                    "description": "No maximum distance for take profit",
                    "loophole": "Set wide take profits for big moves"
                },
                "3": {
                    "name": "Partial Close",
                    "description": "Can close partial positions",
                    "loophole": "Take partial profits, let rest run"
                },
                "4": {
                    "name": "Multiple Accounts",
                    "description": "Can open multiple accounts",
                    "loophole": "Use different accounts for different strategies"
                },
                "5": {
                    "name": "Demo Accounts",
                    "description": "Unlimited demo accounts",
                    "loophole": "Test strategies risk-free before live"
                },
                "6": {
                    "name": "VPS Service",
                    "description": "Free VPS for qualifying accounts",
                    "loophole": "Get free VPS for 24/7 EA operation"
                },
                "7": {
                    "name": "Negative Balance Protection",
                    "description": "Can't lose more than deposit",
                    "loophole": "Trade with confidence, max loss is deposit"
                },
                "8": {
                    "name": "Hedging Allowed",
                    "description": "Can hold buy and sell positions simultaneously",
                    "loophole": "Hedge positions to reduce risk"
                },
                "9": {
                    "name": "Scalping Allowed",
                    "description": "No minimum hold time",
                    "loophole": "Scalp freely without restrictions"
                },
                "10": {
                    "name": "News Trading Allowed",
                    "description": "Can trade during news events",
                    "loophole": "Trade high-impact news for big moves"
                }
            },
            "optimal_trading_times": {
                "london_session": {
                    "time": "08:00-16:00 GMT",
                    "pairs": "EURUSD, GBPUSD, XAUUSD",
                    "advantage": "Highest liquidity, tightest spreads"
                },
                "ny_session": {
                    "time": "13:00-21:00 GMT",
                    "pairs": "EURUSD, GBPUSD, US30, NAS100",
                    "advantage": "High volatility, big moves"
                },
                "overlap": {
                    "time": "13:00-16:00 GMT",
                    "pairs": "All majors",
                    "advantage": "Best trading conditions"
                },
                "crypto": {
                    "time": "24/7",
                    "pairs": "BTCUSD, ETHUSD",
                    "advantage": "Trade anytime, constant opportunities"
                }
            },
            "risk_management_loopholes": {
                "1": "Use 1:500 leverage to maximize small account",
                "2": "Trade during overlap for best conditions",
                "3": "Use Raw Spread account for lowest costs",
                "4": "Scalp with tight stop losses",
                "5": "Take partial profits regularly",
                "6": "Trade crypto 24/7 for constant opportunities",
                "7": "Use VPS for 24/7 EA operation",
                "8": "Hedge positions to reduce risk",
                "9": "Trade news events for big moves",
                "10": "Use multiple accounts for different strategies"
            }
        }

    def save_loopholes(self):
        """Save loopholes"""
        with open(LOOPHOLES_FILE, 'w') as f:
            json.dump(self.loopholes, f, indent=2)

    def get_best_loopholes(self):
        """Get the best loopholes for small accounts"""
        return [
            {
                "name": "Raw Spread Account",
                "description": "Use Raw Spread account for lowest spreads",
                "impact": "Save 50-70% on trading costs",
                "priority": "HIGH"
            },
            {
                "name": "Maximum Leverage",
                "description": "Use 1:500 leverage for small account",
                "impact": "Control $500 with $1",
                "priority": "HIGH"
            },
            {
                "name": "Trade Overlap Hours",
                "description": "Trade during London/NY overlap (13:00-16:00 GMT)",
                "impact": "Best liquidity and tightest spreads",
                "priority": "HIGH"
            },
            {
                "name": "Scalping Strategy",
                "description": "Scalp with tight stop losses",
                "impact": "High win rate, quick profits",
                "priority": "HIGH"
            },
            {
                "name": "Crypto 24/7",
                "description": "Trade crypto 24/7",
                "impact": "Constant opportunities",
                "priority": "MEDIUM"
            },
            {
                "name": "Partial Profits",
                "description": "Take partial profits regularly",
                "impact": "Secure gains, reduce risk",
                "priority": "MEDIUM"
            },
            {
                "name": "VPS Service",
                "description": "Get free VPS for 24/7 EA operation",
                "impact": "Trade even when computer is off",
                "priority": "MEDIUM"
            },
            {
                "name": "Hedging",
                "description": "Hedge positions to reduce risk",
                "impact": "Protect against losses",
                "priority": "LOW"
            },
            {
                "name": "Multiple Accounts",
                "description": "Use different accounts for different strategies",
                "impact": "Organized trading",
                "priority": "LOW"
            },
            {
                "name": "News Trading",
                "description": "Trade high-impact news events",
                "impact": "Big moves, quick profits",
                "priority": "MEDIUM"
            }
        ]

    def display_loopholes(self):
        """Display all loopholes"""
        print("=" * 60)
        print("IC MARKETS LOOPHOLES & ADVANTAGES")
        print("=" * 60)

        best = self.get_best_loopholes()

        print("\nTOP 10 LOOPHOLES FOR SMALL ACCOUNTS:")
        for i, loophole in enumerate(best, 1):
            print(f"\n{i}. {loophole['name']} [{loophole['priority']}]")
            print(f"   {loophole['description']}")
            print(f"   Impact: {loophole['impact']}")

        print("\n" + "=" * 60)
        print("\nOPTIMAL TRADING TIMES:")
        for session, data in self.loopholes['optimal_trading_times'].items():
            print(f"\n  {session.upper()}:")
            print(f"    Time: {data['time']}")
            print(f"    Pairs: {data['pairs']}")
            print(f"    Advantage: {data['advantage']}")

        print("\n" + "=" * 60)
        print("\nHIDDEN ADVANTAGES:")
        for key, advantage in self.loopholes['hidden_advantages'].items():
            print(f"\n  {key}. {advantage['name']}")
            print(f"     {advantage['description']}")
            print(f"     Loophole: {advantage['loophole']}")

        print("\n" + "=" * 60)

    def create_strategy(self):
        """Create optimal strategy using loopholes"""
        strategy = {
            "name": "IC Markets Optimal Strategy",
            "account_type": "Raw Spread",
            "leverage": "1:500",
            "pairs": ["XAUUSD", "BTCUSD", "EURUSD"],
            "timeframes": ["M1", "M5"],
            "trading_hours": "London/NY overlap (13:00-16:00 GMT)",
            "risk_per_trade": "5%",
            "max_positions": 5,
            "stop_loss": "Tight (0.3x ATR)",
            "take_profit": "Tight (0.2x ATR)",
            "strategy": "Scalping with partial profits",
            "rules": [
                "Always use Raw Spread account",
                "Trade during overlap hours",
                "Use maximum leverage",
                "Scalp with tight stops",
                "Take partial profits",
                "Trade crypto 24/7",
                "Use VPS for EAs",
                "Hedge when needed",
                "Trade news events",
                "Use multiple accounts"
            ]
        }

        return strategy

    def continuous_loopholes_loop(self):
        """Main loopholes loop"""
        print(f"IC Markets Loopholes started at {datetime.datetime.now()}")
        print(f"Loopholes: {LOOPHOLES_FILE}")
        print("=" * 60)

        # Display loopholes
        self.display_loopholes()

        # Create strategy
        strategy = self.create_strategy()

        print(f"\nOPTIMAL STRATEGY:")
        print(f"  Account: {strategy['account_type']}")
        print(f"  Leverage: {strategy['leverage']}")
        print(f"  Pairs: {', '.join(strategy['pairs'])}")
        print(f"  Hours: {strategy['trading_hours']}")
        print(f"  Risk: {strategy['risk_per_trade']}")
        print(f"  Strategy: {strategy['strategy']}")

        while True:
            try:
                print(f"\nNext update in 1 hour...")
                print("=" * 60)
                time.sleep(3600)

            except KeyboardInterrupt:
                print("\nIC Markets Loopholes stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    loopholes = ICMarketsLoopholes()
    loopholes.continuous_loopholes_loop()
