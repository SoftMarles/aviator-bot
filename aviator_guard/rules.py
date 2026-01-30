"""
Rule Engine Module
Implements and enforces behavioral protection rules
"""

from typing import List, Tuple, Dict
import time

class RuleEngine:
    """Enforces behavioral protection rules"""

    def __init__(self, session, config: Dict):
        self.session = session
        self.config = config
        self.warnings_issued: List[str] = []

    def check_all_rules(self) -> List[Tuple[str, str]]:
        """Check all rules and return violations"""
        violations = []

        # Check stop-loss rule (CRITICAL)
        if self.check_stop_loss():
            violations.append(("STOP_LOSS", "CRITICAL"))

        # Check loss streak rule (WARNING -> CRITICAL)
        loss_streak_severity = self.check_loss_streak()
        if loss_streak_severity:
            violations.append(("LOSS_STREAK", loss_streak_severity))

        # Check anti-chase rule (CRITICAL)
        if self.check_anti_chase():
            violations.append(("ANTI_CHASE", "CRITICAL"))

        # Check session time rule (WARNING)
        if self.check_session_time():
            violations.append(("SESSION_TIME", "WARNING"))

        # Check bankroll depletion rule (CRITICAL)
        if self.check_bankroll_depletion():
            violations.append(("BANKROLL_DEPLETION", "CRITICAL"))

        return violations

    def check_stop_loss(self) -> bool:
        """Check if stop-loss threshold is reached"""
        if self.session.is_locked:
            return False  # Already locked

        threshold = self.config.get("stop_loss_percent", 10)
        drawdown = self.session.calculate_drawdown()
        return drawdown >= threshold

    def check_loss_streak(self) -> str:
        """Check loss streak rule - returns severity level"""
        losses = self.session.consecutive_losses
        limit = self.config.get("loss_streak_limit", 3)

        if losses >= limit * 2:  # Double the limit = critical
            return "CRITICAL"
        elif losses >= limit:  # At limit = warning
            return "WARNING"
        else:
            return ""  # No violation

    def check_anti_chase(self) -> bool:
        """Check if user is chasing losses with bet escalation"""
        if len(self.session.bet_history) < 2:
            return False

        last_bet = self.session.bet_history[-1]
        prev_bet = self.session.bet_history[-2]

        # Check if previous bet was a loss and current bet is significantly larger
        if prev_bet.result == "LOSS":
            escalation = last_bet.amount / prev_bet.amount if prev_bet.amount > 0 else 1.0
            return escalation > 2.0

        return False

    def check_session_time(self) -> bool:
        """Check if session time limit is reached"""
        limit_minutes = self.config.get("session_time_limit", 45)
        duration = self.session.get_session_duration_minutes()
        return duration >= limit_minutes

    def check_bankroll_depletion(self) -> bool:
        """Check if bankroll is critically low"""
        if self.session.current_bankroll <= 0:
            return True

        # Check if remaining bankroll is less than 5% of starting
        remaining_percent = (self.session.current_bankroll / self.session.starting_bankroll) * 100
        return remaining_percent <= 5.0

    def enforce_rule(self, rule_type: str):
        """Enforce a rule violation"""
        if rule_type == "STOP_LOSS":
            self.session.lock_session(15, "Stop-loss limit reached")
            self._log_rule_trigger("Stop-loss triggered - session locked for 15 minutes")

        elif rule_type == "LOSS_STREAK":
            severity = self.check_loss_streak()
            if severity == "CRITICAL":
                self.session.lock_session(30, f"Loss streak of {self.session.consecutive_losses}")
                self._log_rule_trigger("Critical loss streak - session locked for 30 minutes")
            else:
                self.session.lock_session(10, f"Loss streak of {self.session.consecutive_losses}")
                self._log_rule_trigger("Loss streak - mandatory 10 minute break")

        elif rule_type == "ANTI_CHASE":
            self.session.lock_session(5, "Bet escalation after loss detected")
            self.session.tilt_episodes += 1
            self._log_rule_trigger("Anti-chase rule triggered - 5 minute cooldown")

        elif rule_type == "SESSION_TIME":
            duration = int(self.session.get_session_duration_minutes())
            self.session.lock_session(10, f"Session limit reached ({duration} minutes)")
            self._log_rule_trigger(f"Session time limit - mandatory 10 minute break")

        elif rule_type == "BANKROLL_DEPLETION":
            self.session.lock_session(60, "Bankroll critically low")
            self._log_rule_trigger("Bankroll depletion - session locked for 1 hour")

    def _log_rule_trigger(self, message: str):
        """Log rule trigger for analytics"""
        print(f"[RULE] {message}")
        if hasattr(self.session, 'rules_triggered'):
            self.session.rules_triggered.append(message)

    def get_stop_loss_threshold(self) -> float:
        """Get configured stop-loss threshold"""
        return self.config.get("stop_loss_percent", 10)

    def get_loss_streak_limit(self) -> int:
        """Get configured loss streak limit"""
        return self.config.get("loss_streak_limit", 3)

    def get_session_time_limit(self) -> int:
        """Get configured session time limit in minutes"""
        return self.config.get("session_time_limit", 45)

    def get_rule_status_summary(self) -> Dict:
        """Get summary of current rule status"""
        return {
            "stop_loss": {
                "threshold": self.get_stop_loss_threshold(),
                "current_drawdown": self.session.calculate_drawdown(),
                "triggered": self.session.calculate_drawdown() >= self.get_stop_loss_threshold()
            },
            "loss_streak": {
                "limit": self.get_loss_streak_limit(),
                "current_streak": self.session.consecutive_losses,
                "severity": self.check_loss_streak()
            },
            "session_time": {
                "limit_minutes": self.get_session_time_limit(),
                "current_minutes": self.session.get_session_duration_minutes(),
                "triggered": self.check_session_time()
            },
            "bankroll": {
                "remaining_percent": (self.session.current_bankroll / self.session.starting_bankroll) * 100,
                "critically_low": self.check_bankroll_depletion()
            }
        }