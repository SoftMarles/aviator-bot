#!/usr/bin/env python3
"""
Aviator Guard - Decision-Assist Desktop Overlay
Ethical behavioral protection tool for crash games
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
import json
import os

from session import GameSession
from rules import RuleEngine
from tilt import TiltDetector
from ui import OverlayUI, SetupWindow

class AviatorGuard:
    """Main application controller"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()  # Hide main window

        self.session: Optional[GameSession] = None
        self.rule_engine: Optional[RuleEngine] = None
        self.tilt_detector: Optional[TiltDetector] = None
        self.overlay_ui: Optional[OverlayUI] = None

        self.setup_window = None
        self.is_running = False

        # Load configuration
        self.config = self.load_config()

    def load_config(self) -> dict:
        """Load application configuration"""
        default_config = {
            "stop_loss_percent": 10,
            "loss_streak_limit": 3,
            "session_time_limit": 45,  # minutes
            "overlay_position": {"x": 1200, "y": 50},
            "overlay_size": {"width": 300, "height": 200}
        }

        config_path = "config.json"
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                # Merge with defaults
                default_config.update(config)
            except Exception as e:
                print(f"Error loading config: {e}")

        return default_config

    def save_config(self):
        """Save current configuration"""
        try:
            with open("config.json", 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")

    def start_application(self):
        """Launch the application"""
        self.show_setup_screen()
        self.root.mainloop()

    def show_setup_screen(self):
        """Display the pre-session setup screen"""
        if self.setup_window:
            self.setup_window.destroy()

        self.setup_window = SetupWindow(
            self.root,
            on_start_session=self.start_session,
            config=self.config
        )

    def start_session(self, starting_bankroll: float, risk_profile: str):
        """Start a new gaming session"""
        # Initialize session components
        self.session = GameSession(starting_bankroll, risk_profile)
        self.rule_engine = RuleEngine(self.session, self.config)
        self.tilt_detector = TiltDetector(self.session)

        # Close setup window
        if self.setup_window:
            self.setup_window.destroy()
            self.setup_window = None

        # Create overlay UI
        self.overlay_ui = OverlayUI(
            self.root,
            self.session,
            self.rule_engine,
            self.tilt_detector,
            config=self.config,
            on_end_session=self.end_session
        )

        # Start monitoring loop
        self.is_running = True
        self.start_monitoring_loop()

    def start_monitoring_loop(self):
        """Start the main monitoring loop in a separate thread"""
        def monitor():
            while self.is_running and self.session:
                try:
                    # Update UI
                    if self.overlay_ui:
                        self.overlay_ui.update_display()

                    # Check for rule violations
                    violations = self.rule_engine.check_all_rules()
                    if violations:
                        self.handle_rule_violations(violations)

                    time.sleep(1)  # Update every second

                except Exception as e:
                    print(f"Error in monitoring loop: {e}")
                    time.sleep(1)

        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()

    def handle_rule_violations(self, violations: List[Tuple[str, str]]):
        """Handle rule violations"""
        for rule_type, severity in violations:
            if severity == "CRITICAL":
                self.rule_engine.enforce_rule(rule_type)
                if self.overlay_ui:
                    self.overlay_ui.show_lock_screen(rule_type)
            elif severity == "WARNING":
                if self.overlay_ui:
                    self.overlay_ui.show_warning(rule_type)

    def end_session(self):
        """End the current session"""
        self.is_running = False

        if self.overlay_ui:
            self.overlay_ui.destroy()
            self.overlay_ui = None

        if self.session:
            # Show session analytics
            self.show_session_analytics()

        # Return to setup screen
        self.show_setup_screen()

    def show_session_analytics(self):
        """Display post-session analytics"""
        if not self.session:
            return

        metrics = self.session.get_comprehensive_metrics()

        analytics_window = tk.Toplevel(self.root)
        analytics_window.title("Session Analytics")
        analytics_window.geometry("400x500")
        analytics_window.attributes('-topmost', True)

        # Create analytics display
        frame = ttk.Frame(analytics_window, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Session Summary", font=("Inter", 16, "bold")).pack(pady=(0, 20))

        # Key metrics
        metrics_text = f"""
Duration: {metrics['session_duration_minutes']:.1f} minutes
Total Bets: {metrics['total_bets']}
Starting Bankroll: ${metrics['starting_bankroll']:.2f}
Final Bankroll: ${metrics['current_bankroll']:.2f}
Peak Bankroll: ${metrics['peak_bankroll']:.2f}
Max Drawdown: {metrics['max_drawdown_percent']:.1f}%
Win Rate: {metrics['win_rate']:.1f}%
Longest Win Streak: {metrics['longest_win_streak']}
Longest Loss Streak: {metrics['longest_loss_streak']}
Tilt Episodes: {metrics['tilt_episodes']}
Rules Triggered: {len(metrics['rules_triggered'])}
        """

        ttk.Label(frame, text=metrics_text, font=("Inter", 10)).pack(pady=(0, 20))

        # Close button
        ttk.Button(
            frame,
            text="Close",
            command=analytics_window.destroy
        ).pack()

    def on_closing(self):
        """Handle application closing"""
        self.is_running = False
        self.save_config()
        self.root.quit()

def main():
    """Entry point"""
    print("Starting Aviator Guard...")
    print("Decision-Assist Desktop Overlay")
    print("Ethical behavioral protection tool")
    print("-" * 40)

    app = AviatorGuard()
    app.root.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.start_application()

if __name__ == "__main__":
    main()