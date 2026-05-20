#!/usr/bin/env python3
"""
Nox Daily Planner - Every Day a New Plan
Creates and executes daily trading plans
"""

import json
import time
import datetime
import sqlite3
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
PLANS_DB = NOX_DIR / "plans.db"
CURRENT_PLAN_FILE = NOX_DIR / "current_plan.json"
PLANS_LOG = NOX_DIR / "plans.log"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class DailyPlanner:
    def __init__(self):
        self.db = self.init_database()
        self.current_plan = self.load_current_plan()

    def init_database(self):
        """Initialize plans database"""
        db = sqlite3.connect(str(PLANS_DB))
        db.execute("""
            CREATE TABLE IF NOT EXISTS plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                plan TEXT,
                goals TEXT,
                status TEXT,
                result TEXT,
                timestamp TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS daily_reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                achievements TEXT,
                lessons TEXT,
                improvements TEXT,
                timestamp TEXT
            )
        """)
        db.commit()
        return db

    def load_current_plan(self):
        """Load current plan"""
        if CURRENT_PLAN_FILE.exists():
            with open(CURRENT_PLAN_FILE) as f:
                return json.load(f)
        return None

    def save_current_plan(self):
        """Save current plan"""
        with open(CURRENT_PLAN_FILE, 'w') as f:
            json.dump(self.current_plan, f, indent=2)

    def create_daily_plan(self):
        """Create a new daily plan"""
        today = datetime.date.today().isoformat()
        now = datetime.datetime.now()

        # Analyze yesterday's performance
        yesterday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        yesterday_review = self.review_yesterday(yesterday)

        # Create plan based on analysis
        plan = {
            'date': today,
            'created': now.isoformat(),
            'goals': [],
            'tasks': [],
            'strategy': {},
            'risk_management': {},
            'schedule': []
        }

        # Set goals based on yesterday
        if yesterday_review:
            if yesterday_review.get('win_rate', 0) > 0.6:
                plan['goals'].append("Maintain high win rate")
                plan['goals'].append("Increase position size slightly")
            else:
                plan['goals'].append("Improve entry timing")
                plan['goals'].append("Reduce risk per trade")

        # Default goals
        plan['goals'].append("Take profit on all trades")
        plan['goals'].append("Update best settings")
        plan['goals'].append("Monitor all EAs")

        # Strategy for today
        plan['strategy'] = {
            'focus_pairs': ['XAUUSD', 'BTCUSD'],
            'timeframes': ['M1', 'M5'],
            'risk_per_trade': '5%',
            'max_positions': 5,
            'take_profit_first': True
        }

        # Risk management
        plan['risk_management'] = {
            'max_daily_loss': '10%',
            'max_drawdown': '20%',
            'stop_trading_if': '3 consecutive losses'
        }

        # Schedule
        plan['schedule'] = [
            {'time': '00:00', 'action': 'Check overnight trades'},
            {'time': '08:00', 'action': 'Review morning setup'},
            {'time': '13:00', 'action': 'London session start'},
            {'time': '14:30', 'action': 'NFP check (if Friday)'},
            {'time': '15:30', 'action': 'NY session start'},
            {'time': '20:00', 'action': 'Review daily performance'},
            {'time': '23:00', 'action': 'Update settings'}
        ]

        # Save plan
        self.current_plan = plan
        self.save_current_plan()

        # Store in database
        timestamp = now.isoformat()
        self.db.execute("""
            INSERT INTO plans (date, plan, goals, status, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (today, json.dumps(plan), json.dumps(plan['goals']), 'active', timestamp))

        self.db.commit()

        self.log_plan(f"Created daily plan for {today}")
        self.display_plan(plan)

        return plan

    def review_yesterday(self, date):
        """Review yesterday's performance"""
        cursor = self.db.execute("""
            SELECT result FROM plans WHERE date = ?
        """, (date,))

        result = cursor.fetchone()
        if result:
            return json.loads(result[0])
        return None

    def display_plan(self, plan):
        """Display the plan"""
        print("=" * 60)
        print(f"DAILY PLAN - {plan['date']}")
        print("=" * 60)
        print("")
        print("GOALS:")
        for goal in plan['goals']:
            print(f"  • {goal}")
        print("")
        print("STRATEGY:")
        print(f"  Focus Pairs: {', '.join(plan['strategy']['focus_pairs'])}")
        print(f"  Timeframes: {', '.join(plan['strategy']['timeframes'])}")
        print(f"  Risk/Trade: {plan['strategy']['risk_per_trade']}")
        print(f"  Max Positions: {plan['strategy']['max_positions']}")
        print("")
        print("RISK MANAGEMENT:")
        print(f"  Max Daily Loss: {plan['risk_management']['max_daily_loss']}")
        print(f"  Max Drawdown: {plan['risk_management']['max_drawdown']}")
        print("")
        print("SCHEDULE:")
        for item in plan['schedule']:
            print(f"  {item['time']} - {item['action']}")
        print("")
        print("=" * 60)

    def execute_plan(self):
        """Execute the current plan"""
        if not self.current_plan:
            self.create_daily_plan()

        plan = self.current_plan

        print(f"Executing plan for {plan['date']}...")

        # Execute each task
        for task in plan.get('tasks', []):
            print(f"  Executing: {task}")
            # Task execution would go here

        return True

    def update_plan(self, updates):
        """Update current plan"""
        if self.current_plan:
            self.current_plan.update(updates)
            self.save_current_plan()
            self.log_plan(f"Updated plan: {updates}")

    def end_day_review(self):
        """End of day review"""
        today = datetime.date.today().isoformat()

        # Get today's performance
        cursor = self.db.execute("""
            SELECT result FROM plans WHERE date = ?
        """, (today,))

        result = cursor.fetchone()

        # Create review
        review = {
            'date': today,
            'achievements': [],
            'lessons': [],
            'improvements': []
        }

        if result:
            plan_result = json.loads(result[0])
            if plan_result.get('win_rate', 0) > 0.6:
                review['achievements'].append("High win rate achieved")
            if plan_result.get('profit', 0) > 0:
                review['achievements'].append("Profitable day")

        # Store review
        timestamp = datetime.datetime.now().isoformat()
        self.db.execute("""
            INSERT INTO daily_reviews (date, achievements, lessons, improvements, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (today, json.dumps(review['achievements']),
              json.dumps(review['lessons']), json.dumps(review['improvements']), timestamp))

        self.db.commit()

        self.log_plan(f"End of day review completed")
        self.display_review(review)

        return review

    def display_review(self, review):
        """Display the review"""
        print("=" * 60)
        print(f"DAY REVIEW - {review['date']}")
        print("=" * 60)
        print("")
        print("ACHIEVEMENTS:")
        for achievement in review['achievements']:
            print(f"  ✓ {achievement}")
        print("")
        print("LESSONS:")
        for lesson in review['lessons']:
            print(f"  • {lesson}")
        print("")
        print("IMPROVEMENTS:")
        for improvement in review['improvements']:
            print(f"  → {improvement}")
        print("")
        print("=" * 60)

    def log_plan(self, message):
        """Log plan activity"""
        timestamp = datetime.datetime.now().isoformat()
        log_entry = f"[{timestamp}] {message}\n"
        with open(PLANS_LOG, 'a') as f:
            f.write(log_entry)
        print(f"[PLAN] {message}")

    def get_status(self):
        """Get planner status"""
        cursor = self.db.execute("SELECT COUNT(*) FROM plans")
        total_plans = cursor.fetchone()[0]

        cursor = self.db.execute("SELECT COUNT(*) FROM daily_reviews")
        total_reviews = cursor.fetchone()[0]

        return {
            'total_plans': total_plans,
            'total_reviews': total_reviews,
            'has_current_plan': self.current_plan is not None
        }

    def continuous_planning_loop(self):
        """Main planning loop"""
        print(f"Daily Planner started at {datetime.datetime.now()}")
        print(f"Plans DB: {PLANS_DB}")
        print(f"Current Plan: {CURRENT_PLAN_FILE}")
        print("=" * 60)

        # Create today's plan
        self.create_daily_plan()

        while True:
            try:
                now = datetime.datetime.now()

                # Check if it's a new day
                if now.hour == 0 and now.minute == 0:
                    # End yesterday's review
                    self.end_day_review()

                    # Create new plan
                    self.create_daily_plan()

                status = self.get_status()

                print(f"\nPLANNER STATUS:")
                print(f"  Total Plans: {status['total_plans']}")
                print(f"  Total Reviews: {status['total_reviews']}")
                print(f"  Current Plan: {'Yes' if status['has_current_plan'] else 'No'}")
                print(f"\nNext check in 1 hour...")
                print("=" * 60)

                time.sleep(3600)

            except KeyboardInterrupt:
                print("\nDaily Planner stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    planner = DailyPlanner()
    planner.continuous_planning_loop()
