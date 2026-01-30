"""
Session Management Module
Tracks bankroll, betting history, and session state
"""

import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class Bet:
    """Individual bet record"""
    amount: float
    result: str  # "WIN" or "LOSS"
    multiplier: float
    timestamp: float
    cash_out_multiplier: Optional[float] = None

class GameSession:
    """Manages a single gaming session"""

    def __init__(self, starting_bankroll: float, risk_profile: str):
        self.starting_bankroll = starting_bankroll
        self.current_bankroll = starting_bankroll
        self.peak_bankroll = starting_bankroll
        self.risk_profile = risk_profile  # "conservative", "balanced", "aggressive"
        self.start_time = time.time()

        # Betting history
        self.bet_history: List[Bet] = []

        # Streaks
        self.consecutive_losses = 0
        self.consecutive_wins = 0
        self.longest_loss_streak = 0
        self.longest_win_streak = 0

        # Session state
        self.is_locked = False
        self.lock_until: Optional[float] = None
        self.lock_reason = ""

        # Tilt tracking
        self.tilt_episodes = 0
        self.warnings_ignored = 0

        # Rules tracking
        self.rules_triggered: List[str] = []

    def place_bet(self, amount: float, result: str, multiplier: float, cash_out_multiplier: Optional[float] = None):
        """Record a bet and update session state"""

        # Check if session is locked
        if self.is_locked and time.time() < self.lock_until:
            remaining = int(self.lock_until - time.time())
            return False, f"Session locked for {remaining}s: {self.lock_reason}"

        # Unlock if time has expired
        if self.is_locked and time.time() >= self.lock_until:
            self.unlock_session()

        # Validate bet amount
        if amount <= 0:
            return False, "Invalid bet amount"

        if amount > self.current_bankroll:
            return False, "Insufficient bankroll"

        # Create bet record
        bet = Bet(
            amount=amount,
            result=result,
            multiplier=multiplier,
            timestamp=time.time(),
            cash_out_multiplier=cash_out_multiplier
        )

        self.bet_history.append(bet)

        # Update bankroll
        if result == "WIN":
            profit = amount * (multiplier - 1)
            self.current_bankroll += profit
            self.consecutive_wins += 1
            self.consecutive_losses = 0
            self.longest_win_streak = max(self.longest_win_streak, self.consecutive_wins)
        else:  # LOSS
            self.current_bankroll -= amount
            self.consecutive_losses += 1
            self.consecutive_wins = 0
            self.longest_loss_streak = max(self.longest_loss_streak, self.consecutive_losses)

        # Update peak bankroll
        if self.current_bankroll > self.peak_bankroll:
            self.peak_bankroll = self.current_bankroll

        return True, "Bet recorded"

    def calculate_drawdown(self) -> float:
        """Calculate current drawdown percentage"""
        if self.peak_bankroll <= 0:
            return 0.0
        return ((self.peak_bankroll - self.current_bankroll) / self.peak_bankroll) * 100

    def calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown during session"""
        if not self.bet_history:
            return 0.0

        max_drawdown = 0.0
        running_bankroll = self.starting_bankroll
        peak = self.starting_bankroll

        for bet in self.bet_history:
            # Update running bankroll
            if bet.result == "WIN":
                running_bankroll += bet.amount * (bet.multiplier - 1)
            else:
                running_bankroll -= bet.amount

            # Update peak
            peak = max(peak, running_bankroll)

            # Calculate drawdown
            if peak > 0:
                drawdown = ((peak - running_bankroll) / peak) * 100
                max_drawdown = max(max_drawdown, drawdown)

        return max_drawdown

    def get_recent_bet_escalation(self) -> float:
        """Get bet size escalation from last bet"""
        if len(self.bet_history) < 2:
            return 1.0

        current_bet = self.bet_history[-1].amount
        previous_bet = self.bet_history[-2].amount

        if previous_bet <= 0:
            return 1.0

        return current_bet / previous_bet

    def get_average_bet_size(self) -> float:
        """Calculate average bet size"""
        if not self.bet_history:
            return 0.0

        total_bet_amount = sum(bet.amount for bet in self.bet_history)
        return total_bet_amount / len(self.bet_history)

    def get_win_rate(self) -> float:
        """Calculate win rate percentage"""
        if not self.bet_history:
            return 0.0

        wins = sum(1 for bet in self.bet_history if bet.result == "WIN")
        return (wins / len(self.bet_history)) * 100

    def get_session_duration_minutes(self) -> float:
        """Get session duration in minutes"""
        return (time.time() - self.start_time) / 60

    def get_profit_loss(self) -> float:
        """Get total profit/loss for session"""
        return self.current_bankroll - self.starting_bankroll

    def get_profit_loss_percent(self) -> float:
        """Get profit/loss as percentage of starting bankroll"""
        if self.starting_bankroll <= 0:
            return 0.0
        return (self.get_profit_loss() / self.starting_bankroll) * 100

    def lock_session(self, duration_minutes: int, reason: str):
        """Lock the session for specified duration"""
        self.is_locked = True
        self.lock_until = time.time() + (duration_minutes * 60)
        self.lock_reason = reason
        self.rules_triggered.append(f"{reason} - {duration_minutes}min lock")

    def unlock_session(self):
        """Unlock the session"""
        self.is_locked = False
        self.lock_until = None
        self.lock_reason = ""

    def get_basic_metrics(self) -> Dict:
        """Get basic session metrics for UI display"""
        return {
            'current_bankroll': self.current_bankroll,
            'starting_bankroll': self.starting_bankroll,
            'peak_bankroll': self.peak_bankroll,
            'drawdown_percent': self.calculate_drawdown(),
            'session_duration_minutes': self.get_session_duration_minutes(),
            'consecutive_losses': self.consecutive_losses,
            'consecutive_wins': self.consecutive_wins,
            'total_bets': len(self.bet_history),
            'is_locked': self.is_locked,
            'lock_remaining_seconds': max(0, int(self.lock_until - time.time())) if self.lock_until else 0,
            'lock_reason': self.lock_reason
        }

    def get_comprehensive_metrics(self) -> Dict:
        """Get comprehensive session metrics for analytics"""
        basic = self.get_basic_metrics()
        comprehensive = {
            **basic,
            'max_drawdown_percent': self.calculate_max_drawdown(),
            'longest_loss_streak': self.longest_loss_streak,
            'longest_win_streak': self.longest_win_streak,
            'win_rate': self.get_win_rate(),
            'average_bet_size': self.get_average_bet_size(),
            'profit_loss': self.get_profit_loss(),
            'profit_loss_percent': self.get_profit_loss_percent(),
            'tilt_episodes': self.tilt_episodes,
            'warnings_ignored': self.warnings_ignored,
            'rules_triggered': self.rules_triggered.copy(),
            'recent_bet_escalation': self.get_recent_bet_escalation()
        }
        return comprehensive