#!/usr/bin/env python3
"""
Trader Mindset Module for Nox
- Always take profit
- Never let winners turn to losers
- Protect capital first
- Think like a professional trader
"""

import json
import datetime
from pathlib import Path

# Trading rules
TRADING_RULES = {
    "rule_1": "ALWAYS TAKE PROFIT - Secure gains immediately",
    "rule_2": "NEVER let a winner become a loser",
    "rule_3": "Protect capital above all else",
    "rule_4": "Cut losses fast, let winners run",
    "rule_5": "Trade what you see, not what you think",
    "rule_6": "The trend is your friend",
    "rule_7": "Don't overtrade - quality over quantity",
    "rule_8": "Risk management is everything",
    "rule_9": "Patience pays - wait for setups",
    "rule_10": "Learn from every trade"
}

# EA Optimization Rules
EA_OPTIMIZATIONS = {
    "take_profit": {
        "description": "Always secure gains quickly",
        "settings": {
            "TP_Multiplier": 0.3,  # Tight TP
            "Partial_Close": 0.6,  # Close 60% at 40% TP
            "Trailing_Stop": 0.25,  # Trail with 0.25 ATR
            "Break_Even": 0.1  # Move to BE at 0.1 ATR profit
        }
    },
    "stop_loss": {
        "description": "Protect capital with tight stops",
        "settings": {
            "SL_Multiplier": 0.5,  # Tight SL
            "Max_Risk_Per_Trade": 0.05,  # 5% max risk
            "Daily_Loss_Limit": 0.20  # 20% daily loss limit
        }
    },
    "entry": {
        "description": "Enter on confirmation only",
        "settings": {
            "EMA_Fast": 2,  # Ultra-fast EMA
            "EMA_Slow": 5,  # Fast signal
            "ADX_Threshold": 15,  # Lower threshold for more trades
            "RSI_Period": 3,  # Fast RSI
            "Confirm_Candles": 1  # Single candle confirmation
        }
    },
    "exit": {
        "description": "Exit on weakness, not hope",
        "settings": {
            "Trail_Stop": True,
            "Partial_Close": True,
            "Time_Exit": 300,  # Exit after 5 minutes if no movement
            "Opposite_Signal": True  # Exit on opposite signal
        }
    }
}

class TraderMindset:
    def __init__(self):
        self.rules = TRADING_RULES
        self.optimizations = EA_OPTIMIZATIONS
        self.trade_journal = []
        self.performance = {
            'total_trades': 0,
            'wins': 0,
            'losses': 0,
            'profit': 0.0,
            'max_drawdown': 0.0,
            'consecutive_wins': 0,
            'consecutive_losses': 0
        }

    def apply_take_profit_first(self, ea_name):
        """Apply take-profit-first strategy to EA"""
        config = {
            'TP_Multiplier': 0.3,  # Tight TP
            'SL_Multiplier': 0.5,  # Tight SL
            'Partial_Close': True,
            'Partial_Percent': 0.6,  # Close 60% at 40% TP
            'Trailing_Stop': True,
            'Trailing_Trigger': 0.25,  # Start trailing at 0.25 ATR
            'Trailing_Step': 0.15,  # Trail by 0.15 ATR
            'Break_Even': True,
            'BE_Trigger': 0.1  # Move to BE at 0.1 ATR
        }

        print(f"Applied take-profit-first strategy to {ea_name}")
        print(f"  TP: {config['TP_Multiplier']}x ATR")
        print(f"  SL: {config['SL_Multiplier']}x ATR")
        print(f"  Partial Close: {config['Partial_Percent']*100}% at 40% TP")
        print(f"  Trailing: {config['Trailing_Trigger']}x trigger, {config['Trailing_Step']}x step")

        return config

    def analyze_trade(self, entry_price, exit_price, direction, lot_size):
        """Analyze trade and learn from it"""
        if direction == 'buy':
            profit = (exit_price - entry_price) * lot_size * 100000
        else:
            profit = (entry_price - exit_price) * lot_size * 100000

        self.performance['total_trades'] += 1
        self.performance['profit'] += profit

        if profit > 0:
            self.performance['wins'] += 1
            self.performance['consecutive_wins'] += 1
            self.performance['consecutive_losses'] = 0
            outcome = "WIN"
        else:
            self.performance['losses'] += 1
            self.performance['consecutive_losses'] += 1
            self.performance['consecutive_wins'] = 0
            outcome = "LOSS"

            # Track max drawdown
            if abs(profit) > self.performance['max_drawdown']:
                self.performance['max_drawdown'] = abs(profit)

        trade = {
            'timestamp': datetime.datetime.now().isoformat(),
            'direction': direction,
            'entry': entry_price,
            'exit': exit_price,
            'profit': profit,
            'outcome': outcome
        }

        self.trade_journal.append(trade)

        # Generate insight
        insight = self.generate_insight()
        print(f"Trade: {outcome} ${profit:.2f}")
        print(f"Insight: {insight}")

        return trade, insight

    def generate_insight(self):
        """Generate trading insight based on performance"""
        if self.performance['total_trades'] < 5:
            return "Need more trades for analysis"

        win_rate = self.performance['wins'] / self.performance['total_trades']

        if win_rate > 0.6:
            return "Good win rate - maintain discipline"
        elif win_rate > 0.4:
            return "Average win rate - check entry timing"
        else:
            return "Low win rate - review strategy"

    def get_status(self):
        """Get current trading status"""
        if self.performance['total_trades'] > 0:
            win_rate = self.performance['wins'] / self.performance['total_trades']
        else:
            win_rate = 0

        return {
            'total_trades': self.performance['total_trades'],
            'win_rate': f"{win_rate:.1%}",
            'profit': f"${self.performance['profit']:.2f}",
            'max_drawdown': f"${self.performance['max_drawdown']:.2f}",
            'consecutive_wins': self.performance['consecutive_wins'],
            'consecutive_losses': self.performance['consecutive_losses']
        }

    def suggest_improvement(self):
        """Suggest improvements based on performance"""
        suggestions = []

        if self.performance['total_trades'] > 10:
            win_rate = self.performance['wins'] / self.performance['total_trades']

            if win_rate < 0.4:
                suggestions.append("Consider tightening entry criteria")
                suggestions.append("Reduce position size until win rate improves")

            if self.performance['consecutive_losses'] > 3:
                suggestions.append("Take a break - avoid revenge trading")
                suggestions.append("Review losing trades for patterns")

            if self.performance['max_drawdown'] > 100:
                suggestions.append("Reduce risk per trade")
                suggestions.append("Consider using tighter stop losses")

        return suggestions

# Example usage
if __name__ == "__main__":
    trader = TraderMindset()

    # Apply take-profit-first to all EAs
    eas = ['TrendMagnet', 'NoisyEA', 'SemiHFT', 'HedgeScalper',
           'Scalper', 'BTCScalper', 'GoldSniper', 'SimpleScalp',
           'PriceAction', 'MoneyMaker', 'PowerSession', 'Ultimate', 'OneTouch']

    print("Applying Take-Profit-First Strategy to All EAs...")
    print("="*60)

    for ea in eas:
        trader.apply_take_profit_first(ea)
        print()

    print("="*60)
    print("Trading Rules:")
    for rule in trader.rules.values():
        print(f"  • {rule}")
