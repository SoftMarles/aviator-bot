"""
User Interface Module
Implements overlay UI, setup screens, and alert systems
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
from typing import Dict, Optional, Callable

class OverlayUI:
    """Main overlay UI that sits on top of game window"""

    def __init__(self, root, session, rule_engine, tilt_detector, config: Dict, on_end_session: Callable):
        self.root = root
        self.session = session
        self.rule_engine = rule_engine
        self.tilt_detector = tilt_detector
        self.config = config
        self.on_end_session = on_end_session

        self.overlay_window = None
        self.lock_screen_window = None
        self.active_warnings = {}

        self.create_overlay_window()

    def create_overlay_window(self):
        """Create the main overlay window"""
        self.overlay_window = tk.Toplevel(self.root)
        self.overlay_window.title("Aviator Guard")
        self.overlay_window.attributes('-topmost', True)
        self.overlay_window.attributes('-alpha', 0.9)

        # Position from config
        pos = self.config.get("overlay_position", {"x": 1200, "y": 50})
        size = self.config.get("overlay_size", {"width": 300, "height": 200})
        geometry = f"{size['width']}x{size['height']}+{pos['x']}+{pos['y']}"
        self.overlay_window.geometry(geometry)

        # Make window non-resizable but moveable
        self.overlay_window.resizable(False, False)

        # Dark theme styling
        self.setup_styles()
        self.create_overlay_widgets()

        # Handle window closing
        self.overlay_window.protocol("WM_DELETE_WINDOW", self.on_close_overlay)

    def setup_styles(self):
        """Setup dark theme styles"""
        style = ttk.Style()

        # Configure dark theme
        self.overlay_window.configure(bg='#1e1e1e')

        style.configure('Dark.TFrame', background='#1e1e1e')
        style.configure('Dark.TLabel', background='#1e1e1e', foreground='#ffffff', font=('Inter', 10))
        style.configure('Heading.TLabel', background='#1e1e1e', foreground='#ffffff', font=('Inter', 12, 'bold'))
        style.configure('Metric.TLabel', background='#1e1e1e', foreground='#ffffff', font=('Inter', 11, 'bold'))

    def create_overlay_widgets(self):
        """Create overlay UI widgets"""
        main_frame = ttk.Frame(self.overlay_window, style='Dark.TFrame', padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(header_frame, text="AVIATOR GUARD", style='Heading.TLabel').pack(side=tk.LEFT)

        # End session button
        end_btn = ttk.Button(header_frame, text="End", command=self.on_end_session, width=6)
        end_btn.pack(side=tk.RIGHT)

        # Bankroll section
        bankroll_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        bankroll_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(bankroll_frame, text="Bankroll:", style='Dark.TLabel').pack(side=tk.LEFT)
        self.bankroll_label = ttk.Label(bankroll_frame, text="$0.00", style='Metric.TLabel')
        self.bankroll_label.pack(side=tk.RIGHT)

        # Peak/Drawdown section
        peak_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        peak_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(peak_frame, text="Peak:", style='Dark.TLabel').pack(side=tk.LEFT)
        self.peak_label = ttk.Label(peak_frame, text="$0.00", style='Metric.TLabel')
        self.peak_label.pack(side=tk.RIGHT)

        drawdown_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        drawdown_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(drawdown_frame, text="Drawdown:", style='Dark.TLabel').pack(side=tk.LEFT)
        self.drawdown_label = ttk.Label(drawdown_frame, text="0.0%", style='Metric.TLabel')
        self.drawdown_label.pack(side=tk.RIGHT)

        # Tilt status section
        tilt_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        tilt_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(tilt_frame, text="State:", style='Dark.TLabel').pack(side=tk.LEFT)
        self.tilt_label = ttk.Label(tilt_frame, text="CALM", style='Metric.TLabel')
        self.tilt_label.pack(side=tk.RIGHT)

        # Exit suggestion section
        suggest_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        suggest_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(suggest_frame, text="Exit at:", style='Dark.TLabel').pack(side=tk.LEFT)
        self.suggest_label = ttk.Label(suggest_frame, text="1.5x", style='Metric.TLabel')
        self.suggest_label.pack(side=tk.RIGHT)

        # Lock status (initially hidden)
        self.lock_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        self.lock_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(self.lock_frame, text="Locked:", style='Dark.TLabel', foreground='#ef4444').pack(side=tk.LEFT)
        self.lock_label = ttk.Label(self.lock_frame, text="", style='Metric.TLabel', foreground='#ef4444')
        self.lock_label.pack(side=tk.RIGHT)

        self.lock_frame.pack_forget()  # Hide initially

    def update_display(self):
        """Update overlay display with current session data"""
        if not self.overlay_window or not self.overlay_window.winfo_exists():
            return

        try:
            # Get current metrics
            metrics = self.session.get_basic_metrics()
            tilt_analysis = self.tilt_detector.get_tilt_analysis()

            # Update bankroll display
            self.bankroll_label.config(text=f"${metrics['current_bankroll']:.2f}")
            self.peak_label.config(text=f"${metrics['peak_bankroll']:.2f}")
            self.drawdown_label.config(text=f"{metrics['drawdown_percent']:.1f}%")

            # Color code drawdown
            if metrics['drawdown_percent'] >= 7:
                self.drawdown_label.config(foreground='#ef4444')  # Red
            elif metrics['drawdown_percent'] >= 5:
                self.drawdown_label.config(foreground='#f97316')  # Orange
            else:
                self.drawdown_label.config(foreground='#ffffff')  # White

            # Update tilt status
            self.tilt_label.config(
                text=tilt_analysis['state'],
                foreground=tilt_analysis['state_color']
            )

            # Update exit suggestion
            if tilt_analysis['exit_suggestion']:
                self.suggest_label.config(text=f"{tilt_analysis['exit_suggestion']:.1f}x")
                self.suggest_label.config(foreground='#ffffff')
            else:
                self.suggest_label.config(text="NO PLAY", foreground='#ef4444')

            # Update lock status
            if metrics['is_locked'] and metrics['lock_remaining_seconds'] > 0:
                minutes = metrics['lock_remaining_seconds'] // 60
                seconds = metrics['lock_remaining_seconds'] % 60
                self.lock_label.config(text=f"{minutes}:{seconds:02d}")
                self.lock_frame.pack(fill=tk.X, pady=(0, 5))
            else:
                self.lock_frame.pack_forget()

        except Exception as e:
            print(f"Error updating overlay display: {e}")

    def show_warning(self, rule_type: str):
        """Show dismissible warning popup"""
        if rule_type in self.active_warnings:
            return  # Don't show duplicate warnings

        warning_messages = {
            "LOSS_STREAK": f"Loss streak detected ({self.session.consecutive_losses} losses)\nConsider taking a break.",
            "SESSION_TIME": f"Session time limit reached\n({self.session.get_session_duration_minutes():.0f} minutes)",
            "TILT_WARNING": "Tilt behavior detected\nConsider reducing bet sizes."
        }

        message = warning_messages.get(rule_type, "Warning: Review your play pattern")

        warning_window = tk.Toplevel(self.overlay_window)
        warning_window.title("Aviator Guard - Warning")
        warning_window.attributes('-topmost', True)
        warning_window.configure(bg='#fef3c7')  # Light yellow background
        warning_window.geometry("300x150+1250+300")
        warning_window.resizable(False, False)

        # Warning content
        frame = ttk.Frame(warning_window, padding="15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="⚠ WARNING", font=('Inter', 12, 'bold'), foreground='#d97706', background='#fef3c7').pack(pady=(0, 10))
        ttk.Label(frame, text=message, font=('Inter', 10), foreground='#92400e', background='#fef3c7', justify=tk.CENTER).pack(pady=(0, 15))

        def dismiss_warning():
            warning_window.destroy()
            if rule_type in self.active_warnings:
                del self.active_warnings[rule_type]

        ttk.Button(frame, text="Acknowledge", command=dismiss_warning).pack()

        self.active_warnings[rule_type] = warning_window

        # Auto-dismiss after 10 seconds
        warning_window.after(10000, dismiss_warning)

    def show_tilt_alert(self, tilt_analysis: Dict):
        """Show sticky tilt alert"""
        if 'TILT_ALERT' in self.active_warnings:
            return

        alert_window = tk.Toplevel(self.overlay_window)
        alert_window.title("Aviator Guard - Tilt Alert")
        alert_window.attributes('-topmost', True)
        alert_window.configure(bg='#fed7aa')  # Light orange background
        alert_window.geometry("350x200+1200+400")
        alert_window.resizable(False, False)

        frame = ttk.Frame(alert_window, padding="15")
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="🚨 TILT DETECTED", font=('Inter', 14, 'bold'), foreground='#ea580c', background='#fed7aa').pack(pady=(0, 10))

        reasons = []
        factors = tilt_analysis['factors']

        if factors['loss_streak'] >= 3:
            reasons.append(f"• Loss streak: {factors['loss_streak']}")
        if factors['bet_escalation'] > 1.5:
            reasons.append(f"• Bet escalation: {factors['bet_escalation']:.1f}x")
        if factors['avg_decision_time'] < 2:
            reasons.append(f"• Fast decisions: {factors['avg_decision_time']:.1f}s")

        reason_text = "Detected factors:\n" + "\n".join(reasons[:3])
        ttk.Label(frame, text=reason_text, font=('Inter', 9), foreground='#c2410c', background='#fed7aa').pack(pady=(0, 15))

        def acknowledge_tilt():
            alert_window.destroy()
            self.tilt_detector.reset_warnings_ignored()
            if 'TILT_ALERT' in self.active_warnings:
                del self.active_warnings['TILT_ALERT']

        ttk.Button(frame, text="I Understand", command=acknowledge_tilt).pack()

        self.active_warnings['TILT_ALERT'] = alert_window

    def show_lock_screen(self, rule_type: str):
        """Show fullscreen lock screen"""
        if self.lock_screen_window:
            self.lock_screen_window.destroy()

        self.lock_screen_window = tk.Toplevel(self.root)
        self.lock_screen_window.title("Aviator Guard - Session Locked")
        self.lock_screen_window.attributes('-topmost', True)
        self.lock_screen_window.attributes('-fullscreen', True)
        self.lock_screen_window.configure(bg='#7f1d1d')  # Dark red background

        # Lock screen content
        frame = ttk.Frame(self.lock_screen_window, padding="50")
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        ttk.Label(frame, text="🔒 SESSION LOCKED", font=('Inter', 24, 'bold'), foreground='#fef2f2', background='#7f1d1d').pack(pady=(0, 20))

        lock_messages = {
            "STOP_LOSS": "Stop-loss limit reached\nThis session is no longer optimal",
            "LOSS_STREAK": "Loss streak protection activated\nTake time to reset your approach",
            "ANTI_CHASE": "Bet escalation detected\nProtecting against chase behavior",
            "SESSION_TIME": "Session time limit reached\nMandatory break for responsible gaming",
            "BANKROLL_DEPLETION": "Bankroll critically low\nSession suspended for protection"
        }

        message = lock_messages.get(rule_type, "Session locked for protection")
        ttk.Label(frame, text=message, font=('Inter', 14), foreground='#fecaca', background='#7f1d1d', justify=tk.CENTER).pack(pady=(0, 30))

        # Countdown timer
        self.countdown_label = ttk.Label(frame, text="", font=('Inter', 18, 'bold'), foreground='#ffffff', background='#7f1d1d')
        self.countdown_label.pack(pady=(0, 20))

        ttk.Label(frame, text="No override available - protection active", font=('Inter', 10), foreground='#fca5a5', background='#7f1d1d').pack()

        self.update_countdown()

    def update_countdown(self):
        """Update lock screen countdown"""
        if not self.lock_screen_window or not self.session.is_locked:
            return

        if self.session.lock_until:
            remaining = max(0, int(self.session.lock_until - time.time()))

            if remaining <= 0:
                # Unlock
                if self.lock_screen_window:
                    self.lock_screen_window.destroy()
                    self.lock_screen_window = None
                return

            minutes = remaining // 60
            seconds = remaining % 60
            self.countdown_label.config(text=f"{minutes:02d}:{seconds:02d}")

            # Schedule next update
            self.lock_screen_window.after(1000, self.update_countdown)

    def on_close_overlay(self):
        """Handle overlay window closing"""
        response = messagebox.askyesno(
            "End Session",
            "Are you sure you want to end this session?",
            parent=self.overlay_window
        )
        if response:
            self.on_end_session()

    def destroy(self):
        """Clean up UI resources"""
        if self.lock_screen_window:
            self.lock_screen_window.destroy()

        for warning in self.active_warnings.values():
            if warning and warning.winfo_exists():
                warning.destroy()

        if self.overlay_window:
            self.overlay_window.destroy()

class SetupWindow:
    """Pre-session setup window"""

    def __init__(self, root, on_start_session: Callable, config: Dict):
        self.root = root
        self.on_start_session = on_start_session
        self.config = config

        self.setup_window = None
        self.create_setup_window()

    def create_setup_window(self):
        """Create setup window"""
        self.setup_window = tk.Toplevel(self.root)
        self.setup_window.title("Aviator Guard - Setup")
        self.setup_window.geometry("400x500+600+300")
        self.setup_window.resizable(False, False)
        self.setup_window.attributes('-topmost', True)
        self.setup_window.configure(bg='#1e1e1e')

        # Main content frame
        main_frame = ttk.Frame(self.setup_window, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        ttk.Label(main_frame, text="AVIATOR GUARD", font=('Inter', 18, 'bold'), foreground='#ffffff', background='#1e1e1e').pack(pady=(0, 10))
        ttk.Label(main_frame, text="Decision-Assist Desktop Overlay", font=('Inter', 10), foreground='#9ca3af', background='#1e1e1e').pack(pady=(0, 30))

        # Starting bankroll
        ttk.Label(main_frame, text="Starting Bankroll ($)", font=('Inter', 11, 'bold'), foreground='#ffffff', background='#1e1e1e').pack(anchor=tk.W, pady=(0, 5))
        self.bankroll_entry = ttk.Entry(main_frame, font=('Inter', 11), width=20)
        self.bankroll_entry.pack(fill=tk.X, pady=(0, 20))
        self.bankroll_entry.insert(0, "100.00")

        # Risk profile
        ttk.Label(main_frame, text="Risk Profile", font=('Inter', 11, 'bold'), foreground='#ffffff', background='#1e1e1e').pack(anchor=tk.W, pady=(0, 5))

        self.risk_var = tk.StringVar(value="conservative")
        risk_frame = ttk.Frame(main_frame)
        risk_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Radiobutton(risk_frame, text="Conservative", variable=self.risk_var, value="conservative").pack(anchor=tk.W)
        ttk.Radiobutton(risk_frame, text="Balanced", variable=self.risk_var, value="balanced").pack(anchor=tk.W)
        ttk.Radiobutton(risk_frame, text="Aggressive", variable=self.risk_var, value="aggressive").pack(anchor=tk.W)

        # Protection settings
        ttk.Label(main_frame, text="Protection Settings", font=('Inter', 11, 'bold'), foreground='#ffffff', background='#1e1e1e').pack(anchor=tk.W, pady=(20, 10))

        # Stop-loss
        stop_loss_frame = ttk.Frame(main_frame)
        stop_loss_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(stop_loss_frame, text="Stop-loss:", foreground='#ffffff', background='#1e1e1e').pack(side=tk.LEFT)
        self.stop_loss_var = tk.StringVar(value="10%")
        stop_loss_combo = ttk.Combobox(stop_loss_frame, textvariable=self.stop_loss_var, values=["5%", "10%", "15%"], state="readonly", width=10)
        stop_loss_combo.pack(side=tk.RIGHT)

        # Loss streak limit
        streak_frame = ttk.Frame(main_frame)
        streak_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(streak_frame, text="Loss streak limit:", foreground='#ffffff', background='#1e1e1e').pack(side=tk.LEFT)
        self.streak_var = tk.StringVar(value="3")
        streak_combo = ttk.Combobox(streak_frame, textvariable=self.streak_var, values=["2", "3", "4", "5"], state="readonly", width=10)
        streak_combo.pack(side=tk.RIGHT)

        # Session time limit
        time_frame = ttk.Frame(main_frame)
        time_frame.pack(fill=tk.X, pady=(0, 30))
        ttk.Label(time_frame, text="Session time limit:", foreground='#ffffff', background='#1e1e1e').pack(side=tk.LEFT)
        self.time_var = tk.StringVar(value="45 min")
        time_combo = ttk.Combobox(time_frame, textvariable=self.time_var, values=["30 min", "45 min", "60 min"], state="readonly", width=10)
        time_combo.pack(side=tk.RIGHT)

        # Disclaimer
        disclaimer_text = """DISCLAIMER: This tool does not predict outcomes or guarantee wins.
It is designed for behavioral protection and responsible gaming only."""
        ttk.Label(main_frame, text=disclaimer_text, font=('Inter', 8), foreground='#6b7280', background='#1e1e1e', wraplength=350, justify=tk.CENTER).pack(pady=(0, 20))

        # Start button
        start_btn = ttk.Button(main_frame, text="Start Protected Session", command=self.start_session)
        start_btn.pack(fill=tk.X, pady=(0, 10))

        # Handle window closing
        self.setup_window.protocol("WM_DELETE_WINDOW", self.on_close_setup)

    def start_session(self):
        """Start session with configured parameters"""
        try:
            bankroll = float(self.bankroll_entry.get())
            if bankroll <= 0:
                raise ValueError("Bankroll must be positive")

            risk_profile = self.risk_var.get()

            # Update config with current settings
            self.config["stop_loss_percent"] = int(self.stop_loss_var.get().rstrip("%"))
            self.config["loss_streak_limit"] = int(self.streak_var.get())
            self.config["session_time_limit"] = int(self.time_var.get().split()[0])

            self.on_start_session(bankroll, risk_profile)

        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Please enter a valid bankroll amount: {e}", parent=self.setup_window)

    def on_close_setup(self):
        """Handle setup window closing"""
        self.root.quit()

    def destroy(self):
        """Destroy setup window"""
        if self.setup_window:
            self.setup_window.destroy()