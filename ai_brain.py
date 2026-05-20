#!/usr/bin/env python3
"""
Nox AI Brain - Self-thinking, self-improving AI
Makes decisions, learns from results, optimizes continuously
"""

import json
import time
import datetime
import sqlite3
import random
from pathlib import Path

# Data paths
NOX_DIR = Path.home() / ".nox"
BRAIN_DB = NOX_DIR / "brain.db"
DECISIONS_LOG = NOX_DIR / "decisions.log"
INSIGHTS_FILE = NOX_DIR / "insights.json"

# Ensure directories exist
NOX_DIR.mkdir(exist_ok=True)

class AIBrain:
    def __init__(self):
        self.db = self.init_database()
        self.insights = self.load_insights()
        self.decision_history = []
        self.learning_rate = 0.1
        self.confidence_threshold = 0.7

    def init_database(self):
        """Initialize brain database"""
        db = sqlite3.connect(str(BRAIN_DB))
        db.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                decision TEXT,
                context TEXT,
                confidence REAL,
                outcome TEXT,
                learning TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT,
                fact TEXT,
                confidence REAL,
                source TEXT,
                timestamp TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS strategies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                description TEXT,
                success_rate REAL,
                avg_profit REAL,
                risk_level TEXT,
                timestamp TEXT
            )
        """)
        db.commit()
        return db

    def load_insights(self):
        """Load accumulated insights"""
        if INSIGHTS_FILE.exists():
            with open(INSIGHTS_FILE) as f:
                return json.load(f)
        return {
            'market_patterns': {},
            'ea_performance': {},
            'user_preferences': {},
            'optimization_history': [],
            'predictions': []
        }

    def save_insights(self):
        """Save insights"""
        with open(INSIGHTS_FILE, 'w') as f:
            json.dump(self.insights, f, indent=2)

    def think(self, context, options):
        """Think about a decision and choose best option"""
        # Analyze context
        analysis = self.analyze_context(context)

        # Evaluate options
        evaluations = []
        for option in options:
            score = self.evaluate_option(option, analysis)
            evaluations.append({
                'option': option,
                'score': score,
                'confidence': self.calculate_confidence(option, analysis)
            })

        # Choose best option
        best = max(evaluations, key=lambda x: x['score'])

        # Log decision
        self.log_decision(best['option'], context, best['confidence'])

        return best

    def analyze_context(self, context):
        """Analyze context and extract insights"""
        analysis = {
            'timestamp': datetime.datetime.now().isoformat(),
            'market_conditions': self.assess_market_conditions(),
            'risk_level': self.assess_risk_level(context),
            'opportunity_score': self.calculate_opportunity(context)
        }
        return analysis

    def assess_market_conditions(self):
        """Assess current market conditions"""
        # This would integrate with real market data
        conditions = ['trending', 'ranging', 'volatile', 'quiet']
        return random.choice(conditions)

    def assess_risk_level(self, context):
        """Assess risk level of context"""
        risk_factors = {
            'high_volatility': 0.3,
            'news_events': 0.2,
            'low_liquidity': 0.2,
            'weekend': 0.1
        }

        risk_score = 0
        for factor, weight in risk_factors.items():
            if factor in str(context).lower():
                risk_score += weight

        if risk_score > 0.5:
            return 'high'
        elif risk_score > 0.2:
            return 'medium'
        return 'low'

    def calculate_opportunity(self, context):
        """Calculate opportunity score"""
        # Higher score = better opportunity
        base_score = 0.5

        # Adjust based on context
        if 'trend' in str(context).lower():
            base_score += 0.2
        if 'support' in str(context).lower() or 'resistance' in str(context).lower():
            base_score += 0.15
        if 'breakout' in str(context).lower():
            base_score += 0.1

        return min(base_score, 1.0)

    def evaluate_option(self, option, analysis):
        """Evaluate an option based on analysis"""
        base_score = 0.5

        # Historical performance
        historical_success = self.get_historical_success(option)
        base_score += historical_success * 0.3

        # Market condition alignment
        if analysis['market_conditions'] == 'trending' and 'trend' in str(option).lower():
            base_score += 0.15

        # Risk adjustment
        if analysis['risk_level'] == 'high':
            base_score -= 0.2
        elif analysis['risk_level'] == 'low':
            base_score += 0.1

        # Opportunity bonus
        base_score += analysis['opportunity_score'] * 0.15

        return min(max(base_score, 0), 1)

    def calculate_confidence(self, option, analysis):
        """Calculate confidence in decision"""
        # Base confidence
        confidence = 0.5

        # Historical data confidence
        historical_count = self.get_historical_count(option)
        if historical_count > 100:
            confidence += 0.2
        elif historical_count > 50:
            confidence += 0.15
        elif historical_count > 10:
            confidence += 0.1

        # Analysis confidence
        if analysis['opportunity_score'] > 0.7:
            confidence += 0.15

        return min(confidence, 1.0)

    def get_historical_success(self, option):
        """Get historical success rate for similar options"""
        # Query database for similar decisions
        cursor = self.db.execute("""
            SELECT AVG(CASE WHEN outcome = 'success' THEN 1.0 ELSE 0.0 END)
            FROM decisions
            WHERE decision LIKE ?
        """, (f"%{option}%",))

        result = cursor.fetchone()
        return result[0] if result[0] else 0.5

    def get_historical_count(self, option):
        """Get count of historical decisions for option"""
        cursor = self.db.execute("""
            SELECT COUNT(*) FROM decisions WHERE decision LIKE ?
        """, (f"%{option}%",))

        result = cursor.fetchone()
        return result[0] if result[0] else 0

    def log_decision(self, decision, context, confidence):
        """Log decision for learning"""
        timestamp = datetime.datetime.now().isoformat()

        self.db.execute("""
            INSERT INTO decisions (timestamp, decision, context, confidence)
            VALUES (?, ?, ?, ?)
        """, (timestamp, str(decision), str(context), confidence))

        self.db.commit()

        # Log to file
        log_entry = f"[{timestamp}] Decision: {decision} | Confidence: {confidence:.2f}\n"
        with open(DECISIONS_LOG, 'a') as f:
            f.write(log_entry)

        self.decision_history.append({
            'timestamp': timestamp,
            'decision': decision,
            'confidence': confidence
        })

    def learn_from_outcome(self, decision_id, outcome, profit=None):
        """Learn from decision outcome"""
        # Update decision with outcome
        self.db.execute("""
            UPDATE decisions SET outcome = ? WHERE id = ?
        """, (outcome, decision_id))

        # Extract learning
        learning = self.extract_learning(decision_id, outcome, profit)

        # Update knowledge base
        self.update_knowledge(learning)

        # Optimize strategies
        self.optimize_strategies()

        self.db.commit()

        return learning

    def extract_learning(self, decision_id, outcome, profit):
        """Extract learning from outcome"""
        # Get decision details
        cursor = self.db.execute("""
            SELECT decision, context, confidence FROM decisions WHERE id = ?
        """, (decision_id,))

        result = cursor.fetchone()
        if not result:
            return "No decision found"

        decision, context, confidence = result

        learning_points = []

        if outcome == 'success':
            learning_points.append(f"Effective decision: {decision}")
            if profit:
                learning_points.append(f"Profit: ${profit:.2f}")
        else:
            learning_points.append(f"Failed decision: {decision}")
            learning_points.append(f"Need to improve: {context}")

        # Update insights
        self.insights['optimization_history'].append({
            'timestamp': datetime.datetime.now().isoformat(),
            'decision': decision,
            'outcome': outcome,
            'profit': profit
        })

        self.save_insights()

        return " | ".join(learning_points)

    def update_knowledge(self, learning):
        """Update knowledge base with new learning"""
        self.db.execute("""
            INSERT INTO knowledge (domain, fact, confidence, source, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, ('trading', learning, 0.8, 'experience', datetime.datetime.now().isoformat()))

        self.db.commit()

    def optimize_strategies(self):
        """Optimize strategies based on accumulated knowledge"""
        # Analyze recent decisions
        cursor = self.db.execute("""
            SELECT decision, outcome, confidence
            FROM decisions
            ORDER BY timestamp DESC
            LIMIT 100
        """)

        decisions = cursor.fetchall()

        # Calculate success rates
        success_count = sum(1 for _, outcome, _ in decisions if outcome == 'success')
        total_count = len(decisions)

        if total_count > 0:
            success_rate = success_count / total_count
            self.insights['overall_success_rate'] = success_rate

            # Adjust learning rate based on performance
            if success_rate > 0.7:
                self.learning_rate = min(self.learning_rate * 1.1, 0.3)
            elif success_rate < 0.4:
                self.learning_rate = max(self.learning_rate * 0.9, 0.05)

        self.save_insights()

    def predict_outcome(self, context, action):
        """Predict outcome of an action"""
        # Get similar past decisions
        cursor = self.db.execute("""
            SELECT outcome, confidence
            FROM decisions
            WHERE decision LIKE ? AND context LIKE ?
            ORDER BY timestamp DESC
            LIMIT 10
        """, (f"%{action}%", f"%{context}%"))

        results = cursor.fetchall()

        if not results:
            return {'prediction': 'unknown', 'confidence': 0.5}

        # Calculate prediction
        success_count = sum(1 for outcome, _ in results if outcome == 'success')
        success_rate = success_count / len(results)

        avg_confidence = sum(conf for _, conf in results) / len(results)

        return {
            'prediction': 'success' if success_rate > 0.6 else 'failure',
            'confidence': avg_confidence,
            'success_rate': success_rate,
            'sample_size': len(results)
        }

    def generate_report(self):
        """Generate brain status report"""
        cursor = self.db.execute("""
            SELECT COUNT(*) FROM decisions
        """)
        total_decisions = cursor.fetchone()[0]

        cursor = self.db.execute("""
            SELECT COUNT(*) FROM decisions WHERE outcome = 'success'
        """)
        successful_decisions = cursor.fetchone()[0]

        cursor = self.db.execute("""
            SELECT COUNT(*) FROM knowledge
        """)
        knowledge_count = cursor.fetchone()[0]

        report = {
            'timestamp': datetime.datetime.now().isoformat(),
            'total_decisions': total_decisions,
            'successful_decisions': successful_decisions,
            'success_rate': f"{(successful_decisions/total_decisions*100):.1f}%" if total_decisions > 0 else "N/A",
            'knowledge_count': knowledge_count,
            'learning_rate': self.learning_rate,
            'confidence_threshold': self.confidence_threshold,
            'recent_insights': self.insights.get('optimization_history', [])[-5:]
        }

        return report

    def continuous_thinking_loop(self):
        """Main thinking loop - always learning, always improving"""
        print(f"AI Brain started at {datetime.datetime.now()}")
        print(f"Brain DB: {BRAIN_DB}")
        print(f"Decisions Log: {DECISIONS_LOG}")
        print("=" * 60)

        while True:
            try:
                # Generate report
                report = self.generate_report()

                print(f"\nBRAIN STATUS:")
                print(f"  Total Decisions: {report['total_decisions']}")
                print(f"  Success Rate: {report['success_rate']}")
                print(f"  Knowledge: {report['knowledge_count']}")
                print(f"  Learning Rate: {report['learning_rate']:.3f}")
                print(f"\nNext analysis in 5 minutes...")
                print("=" * 60)

                # Sleep for 5 minutes
                time.sleep(300)

            except KeyboardInterrupt:
                print("\nAI Brain stopped.")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(60)

if __name__ == "__main__":
    brain = AIBrain()
    brain.continuous_thinking_loop()
