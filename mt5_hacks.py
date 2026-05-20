#!/usr/bin/env python3
"""
MT5 Hacks - All the tricks to make money
"""

import json
import time
import datetime
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
MT5_HACKS_FILE = NOX_DIR / "mt5_hacks.json"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class MT5Hacks:
    def __init__(self):
        self.hacks = self.load_hacks()

    def load_hacks(self):
        """Load MT5 hacks"""
        if MT5_HACKS_FILE.exists():
            with open(MT5_HACKS_FILE) as f:
                return json.load(f)
        return {
            "ea_hacks": {
                "1": {
                    "name": "Multi-Timeframe Confirmation",
                    "description": "Use multiple timeframes for entry confirmation",
                    "hack": "Check H1 trend before M1 entry",
                    "impact": "Higher win rate"
                },
                "2": {
                    "name": "Spread Filter",
                    "description": "Only trade when spread is low",
                    "hack": "Check spread before entry, skip if too high",
                    "impact": "Lower costs"
                },
                "3": {
                    "name": "Volatility Filter",
                    "description": "Trade only during high volatility",
                    "hack": "Use ATR to filter low-volatility periods",
                    "impact": "Bigger moves"
                },
                "4": {
                    "name": "Session Filter",
                    "description": "Trade only during active sessions",
                    "hack": "London/NY overlap is best",
                    "impact": "Better liquidity"
                },
                "5": {
                    "name": "News Filter",
                    "description": "Avoid trading during high-impact news",
                    "hack": "Check economic calendar",
                    "impact": "Avoid slippage"
                },
                "6": {
                    "name": "Partial Close",
                    "description": "Close partial positions at target",
                    "hack": "Close 50% at 1:1 RR, let rest run",
                    "impact": "Secure profits"
                },
                "7": {
                    "name": "Break-Even Stop",
                    "description": "Move stop to break-even after target",
                    "hack": "Move SL to entry after 1:1 RR",
                    "impact": "Risk-free trade"
                },
                "8": {
                    "name": "Trailing Stop",
                    "description": "Trail stop to lock profits",
                    "hack": "Use ATR-based trailing",
                    "impact": "Maximize gains"
                },
                "9": {
                    "name": "Time-Based Exit",
                    "description": "Exit trades after certain time",
                    "hack": "Close after 4 hours if no profit",
                    "impact": "Free up capital"
                },
                "10": {
                    "name": "Opposite Signal Exit",
                    "description": "Exit on opposite signal",
                    "hack": "Close buy when sell signal appears",
                    "impact": "Quick reversal"
                }
            },
            "backtest_hacks": {
                "1": {
                    "name": "Use Real Spread",
                    "description": "Use real spread in backtest",
                    "hack": "Enable 'Use real spread' in settings",
                    "impact": "Accurate results"
                },
                "2": {
                    "name": "Every Tick Mode",
                    "description": "Use Every Tick mode for accuracy",
                    "hack": "Select 'Every tick' in strategy tester",
                    "impact": "Most accurate"
                },
                "3": {
                    "name": "Long Period",
                    "description": "Backtest for long period",
                    "hack": "Use 1+ years of data",
                    "impact": "More reliable"
                },
                "4": {
                    "name": "Multiple Symbols",
                    "description": "Test on multiple symbols",
                    "hack": "Test on XAUUSD, BTCUSD, EURUSD",
                    "impact": "Versatile EA"
                },
                "5": {
                    "name": "Walk-Forward",
                    "description": "Use walk-forward optimization",
                    "hack": "Optimize on 70%, test on 30%",
                    "impact": "Avoid overfitting"
                }
            },
            "optimization_hacks": {
                "1": {
                    "name": "Genetic Algorithm",
                    "description": "Use genetic algorithm for optimization",
                    "hack": "Enable 'Slow complete algorithm'",
                    "impact": "Better parameters"
                },
                "2": {
                    "name": "Custom Criterion",
                    "description": "Use custom optimization criterion",
                    "hack": "Use 'Custom max' for profit factor",
                    "impact": "Better results"
                },
                "3": {
                    "name": "Forward Testing",
                    "description": "Forward test after optimization",
                    "hack": "Use forward period to validate",
                    "impact": "Confirm results"
                },
                "4": {
                    "name": "Multi-Objective",
                    "description": "Optimize for multiple objectives",
                    "hack": "Balance profit and drawdown",
                    "impact": "Safer trading"
                }
            },
            "execution_hacks": {
                "1": {
                    "name": "Market Orders",
                    "description": "Use market orders for instant fills",
                    "hack": "Always use market orders, not pending",
                    "impact": "Faster execution"
                },
                "2": {
                    "name": "Slippage Setting",
                    "description": "Set high slippage tolerance",
                    "hack": "Set deviation to 500+ points",
                    "impact": "Avoid rejections"
                },
                "3": {
                    "name": "Fill Policy",
                    "description": "Use FOK fill policy",
                    "hack": "Set filling to FOK",
                    "impact": "Instant fill"
                },
                "4": {
                    "name": "Magic Number",
                    "description": "Use unique magic numbers",
                    "hack": "Different magic for each EA",
                    "impact": "Track performance"
                }
            },
            "risk_management_hacks": {
                "1": {
                    "name": "Fixed Fractional",
                    "description": "Risk fixed percentage per trade",
                    "hack": "Risk 2-5% per trade",
                    "impact": "Consistent risk"
                },
                "2": {
                    "name": "Position Sizing",
                    "description": "Size positions based on risk",
                    "hack": "Calculate lot size from stop loss",
                    "impact": "Proper sizing"
                },
                "3": {
                    "name": "Daily Loss Limit",
                    "description": "Set daily loss limit",
                    "hack": "Stop trading after 10% daily loss",
                    "impact": "Protect capital"
                },
                "4": {
                    "name": "Drawdown Limit",
                    "description": "Set maximum drawdown",
                    "hack": "Stop trading after 20% drawdown",
                    "impact": "Preserve capital"
                }
            },
            "secret_hacks": {
                "1": {
                    "name": "Hedge Positions",
                    "description": "Hold buy and sell simultaneously",
                    "hack": "Hedge to reduce risk",
                    "impact": "Protected positions"
                },
                "2": {
                    "name": "Grid Trading",
                    "description": "Place grid of orders",
                    "hack": "Grid at support/resistance levels",
                    "impact": "Capture swings"
                },
                "3": {
                    "name": "Martingale",
                    "description": "Double down on losses",
                    "hack": "Increase lot after loss (risky)",
                    "impact": "Recover losses (risky)"
                },
                "4": {
                    "name": "Scalping",
                    "description": "Quick in-and-out trades",
                    "hack": "M1 timeframe, tight TP",
                    "impact": "High frequency"
                },
                "5": {
                    "name": "News Trading",
                    "description": "Trade during news events",
                    "hack": "Enter before news release",
                    "impact": "Big moves"
                }
            }
        }

    def save_hacks(self):
        """Save hacks"""
        with open(MT5_HACKS_FILE, 'w') as f:
            json.dump(self.hacks, f, indent=2)

    def display_hacks(self):
        """Display all hacks"""
        print("=" * 60)
        print("MT5 HACKS - ALL THE TRICKS TO MAKE MONEY")
        print("=" * 60)

        for category, hacks in self.hacks.items():
            print(f"\n{category.upper().replace('_', ' ')}:")
            for key, hack in hacks.items():
                print(f"\n  {key}. {hack['name']}")
                print(f"     {hack['description']}")
                print(f"     Hack: {hack['hack']}")
                print(f"     Impact: {hack['impact']}")

        print("\n" + "=" * 60)

    def get_best_hacks(self):
        """Get the best hacks for making money"""
        return [
            {
                "name": "Multi-Timeframe Confirmation",
                "description": "Use H1 trend for M1 entries",
                "impact": "Higher win rate",
                "priority": "HIGH"
            },
            {
                "name": "Partial Close + Break-Even",
                "description": "Close 50% at 1:1, move SL to entry",
                "impact": "Risk-free trades",
                "priority": "HIGH"
            },
            {
                "name": "Session Filter",
                "description": "Trade London/NY overlap only",
                "impact": "Best conditions",
                "priority": "HIGH"
            },
            {
                "name": "ATR-Based TP/SL",
                "description": "Use ATR for dynamic TP/SL",
                "impact": "Adaptive targets",
                "priority": "HIGH"
            },
            {
                "name": "Trailing Stop",
                "description": "Trail stop to lock profits",
                "impact": "Maximize gains",
                "priority": "HIGH"
            },
            {
                "name": "Spread Filter",
                "description": "Only trade when spread is low",
                "impact": "Lower costs",
                "priority": "MEDIUM"
            },
            {
                "name": "News Filter",
                "description": "Avoid high-impact news",
                "impact": "Avoid slippage",
                "priority": "MEDIUM"
            },
            {
                "name": "Genetic Optimization",
                "description": "Use genetic algorithm for parameters",
                "impact": "Better settings",
                "priority": "MEDIUM"
            },
            {
                "name": "Walk-Forward Testing",
                "description": "Optimize on 70%, test on 30%",
                "impact": "Avoid overfitting",
                "priority": "MEDIUM"
            },
            {
                "name": "Daily Loss Limit",
                "description": "Stop after 10% daily loss",
                "impact": "Protect capital",
                "priority": "HIGH"
            }
        ]

    def continuous_hacks_loop(self):
        """Main hacks loop"""
        print(f"MT5 Hacks started at {datetime.datetime.now()}")
        print(f"Hacks: {MT5_HACKS_FILE}")
        print("=" * 60)

        # Display hacks
        self.display_hacks()

        # Show best hacks
        best = self.get_best_hacks()

        print(f"\nTOP 10 HACKS FOR MAKING MONEY:")
        for i, hack in enumerate(best, 1):
            print(f"\n{i}. {hack['name']} [{hack['priority']}]")
            print(f"   {hack['description']}")
            print(f"   Impact: {hack['impact']}")

        while True:
            try:
                print(f"\nNext update in 1 hour...")
                print("=" * 60)
                time.sleep(3600)

            except KeyboardInterrupt:
                print("\nMT5 Hacks stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    hacks = MT5Hacks()
    hacks.continuous_hacks_loop()
