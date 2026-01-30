"""
Tilt Detection Module
Analyzes behavioral patterns to detect emotional decision-making
"""

import time
from typing import List, Optional, Tuple, Dict
from collections import deque

class TiltDetector:
    """Detects tilt behavior through pattern analysis"""

    def __init__(self, session):
        self.session = session
        self.decision_times: deque = deque(maxlen=10)  # Last 10 decision times
        self.warnings_ignored = 0
        self.last_warning_time = 0

    def calculate_tilt_score(self) -> int:
        """Calculate tilt score (0-10 scale)"""
        score = 0

        # Loss streak component (0-5 points)
        losses = self.session.consecutive_losses
        if losses >= 2:
            score += 2
        if losses >= 4:
            score += 2
        if losses >= 6:
            score += 1

        # Bet escalation component (0-5 points)
        escalation = self.session.get_recent_bet_escalation()
        if escalation > 1.5 and self._was_previous_bet_loss():
            score += 3
        if escalation > 2.0:
            score += 2

        # Decision time component (0-2 points)
        avg_decision_time = self.get_average_decision_time()
        if avg_decision_time < 3.0:  # Less than 3 seconds
            score += 1
        if avg_decision_time < 1.5:  # Less than 1.5 seconds
            score += 1

        # Warnings ignored component (0-4 points)
        if self.warnings_ignored > 0:
            score += min(self.warnings_ignored * 2, 4)

        # Betting frequency component (0-2 points)
        bets_per_minute = self.get_betting_frequency()
        if bets_per_minute > 10:
            score += 1
        if bets_per_minute > 15:
            score += 1

        return min(score, 10)  # Cap at 10

    def get_tilt_state(self) -> str:
        """Get current tilt state based on score"""
        score = self.calculate_tilt_score()

        if score <= 2:
            return "CALM"
        elif score <= 4:
            return "CAUTION"
        elif score <= 6:
            return "WARNING"
        else:
            return "TILT_DETECTED"

    def get_exit_suggestion(self) -> Tuple[Optional[float], str]:
        """Get conservative exit suggestion based on current state"""
        state = self.get_tilt_state()
        losses = self.session.consecutive_losses
        session_profit = self.session.get_profit_loss_percent()

        # Base suggestions by tilt state
        base_suggestions = {
            "CALM": 1.5,
            "CAUTION": 1.3,
            "WARNING": 1.2,
            "TILT_DETECTED": None
        }

        if state == "TILT_DETECTED":
            return None, "Do not play - take a break"

        # Get base suggestion
        suggestion = base_suggestions[state]

        # Adjust based on loss streak (more conservative)
        if losses > 0:
            adjustment = min(losses * 0.1, 0.3)  # Max 0.3x reduction
            suggestion = max(1.1, suggestion - adjustment)

        # Further adjust if session is negative
        if session_profit < -5:  # If down more than 5%
            suggestion = max(1.1, suggestion - 0.1)

        return suggestion, f"Cash out at {suggestion:.1f}x"

    def record_decision_time(self, decision_time_seconds: float):
        """Record time taken to make a decision"""
        self.decision_times.append(decision_time_seconds)

    def get_average_decision_time(self) -> float:
        """Get average decision time from recent decisions"""
        if not self.decision_times:
            return 5.0  # Default assumption: 5 seconds

        return sum(self.decision_times) / len(self.decision_times)

    def get_betting_frequency(self) -> float:
        """Calculate betting frequency (bets per minute)"""
        if len(self.session.bet_history) < 2:
            return 0.0

        # Look at last 10 bets or all bets if less than 10
        recent_bets = self.session.bet_history[-10:]
        time_span = recent_bets[-1].timestamp - recent_bets[0].timestamp

        if time_span <= 0:
            return 0.0

        # Convert to bets per minute
        bets_per_second = len(recent_bets) / time_span
        return bets_per_second * 60

    def _was_previous_bet_loss(self) -> bool:
        """Check if previous bet was a loss"""
        if len(self.session.bet_history) < 2:
            return False
        return self.session.bet_history[-2].result == "LOSS"

    def increment_warnings_ignored(self):
        """Increment the count of ignored warnings"""
        self.warnings_ignored += 1
        self.last_warning_time = time.time()

    def reset_warnings_ignored(self):
        """Reset ignored warnings count (e.g., after user acknowledges)"""
        self.warnings_ignored = 0

    def get_tilt_analysis(self) -> Dict:
        """Get detailed tilt analysis for UI display"""
        score = self.calculate_tilt_score()
        state = self.get_tilt_state()
        suggestion = self.get_exit_suggestion()

        return {
            "score": score,
            "state": state,
            "state_color": self._get_state_color(state),
            "exit_suggestion": suggestion[0],
            "exit_message": suggestion[1],
            "factors": {
                "loss_streak": self.session.consecutive_losses,
                "bet_escalation": self.session.get_recent_bet_escalation(),
                "avg_decision_time": self.get_average_decision_time(),
                "betting_frequency": self.get_betting_frequency(),
                "warnings_ignored": self.warnings_ignored
            },
            "recommendations": self._get_recommendations(state, score)
        }

    def _get_state_color(self, state: str) -> str:
        """Get color code for tilt state"""
        colors = {
            "CALM": "#22c55e",      # Green
            "CAUTION": "#eab308",   # Amber
            "WARNING": "#f97316",   # Orange
            "TILT_DETECTED": "#ef4444"  # Red
        }
        return colors.get(state, "#6b7280")  # Default gray

    def _get_recommendations(self, state: str, score: int) -> List[str]:
        """Get behavioral recommendations based on tilt state"""
        recommendations = []

        if state == "CALM":
            recommendations.append("Maintain current approach")
            recommendations.append("Stick to your exit strategy")

        elif state == "CAUTION":
            recommendations.append("Consider smaller bet sizes")
            recommendations.append("Take time with decisions")

        elif state == "WARNING":
            recommendations.append("Strongly consider taking a break")
            recommendations.append("Reduce bet sizes significantly")
            recommendations.append("Cash out earlier than planned")

        elif state == "TILT_DETECTED":
            recommendations.append("Stop playing immediately")
            recommendations.append("Take at least a 15-minute break")
            recommendations.append("Review your session goals")

        # Add specific recommendations based on factors
        if self.session.consecutive_losses >= 3:
            recommendations.append("Long loss streak detected - high tilt risk")

        if self.get_average_decision_time() < 2.0:
            recommendations.append("Slow down - you're deciding too quickly")

        if self.session.get_recent_bet_escalation() > 1.5:
            recommendations.append("Bet escalation detected - avoid chasing")

        return recommendations