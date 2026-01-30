"""
Configuration Module
Default settings and configuration management
"""

DEFAULT_CONFIG = {
    # Rule thresholds
    "stop_loss_percent": 10,        # Stop-loss at 10% drawdown
    "loss_streak_limit": 3,         # Trigger protection after 3 losses
    "session_time_limit": 45,       # Session limit in minutes
    "anti_chase_multiplier": 2.0,   # Bet escalation threshold

    # UI settings
    "overlay_position": {"x": 1200, "y": 50},
    "overlay_size": {"width": 300, "height": 200},
    "overlay_opacity": 0.9,

    # Tilt detection sensitivity
    "tilt_decision_time_fast": 3.0,     # Fast decision threshold (seconds)
    "tilt_decision_time_very_fast": 1.5, # Very fast decision threshold
    "tilt_betting_frequency_high": 10,   # High frequency threshold (bets/min)
    "tilt_betting_frequency_very_high": 15, # Very high frequency threshold

    # Lock durations (minutes)
    "lock_duration_stop_loss": 15,
    "lock_duration_loss_streak": 10,
    "lock_duration_anti_chase": 5,
    "lock_duration_session_time": 10,
    "lock_duration_bankroll_depletion": 60,

    # Exit suggestions by risk profile
    "exit_suggestions": {
        "conservative": {
            "calm": 1.3,
            "caution": 1.2,
            "warning": 1.15,
            "tilt": None
        },
        "balanced": {
            "calm": 1.5,
            "caution": 1.3,
            "warning": 1.2,
            "tilt": None
        },
        "aggressive": {
            "calm": 1.8,
            "caution": 1.5,
            "warning": 1.3,
            "tilt": None
        }
    },

    # Color scheme (dark theme)
    "colors": {
        "background": "#1e1e1e",
        "text_primary": "#ffffff",
        "text_secondary": "#9ca3af",
        "text_muted": "#6b7280",
        "state_calm": "#22c55e",
        "state_caution": "#eab308",
        "state_warning": "#f97316",
        "state_tilt": "#ef4444",
        "warning_bg": "#fef3c7",
        "warning_text": "#d97706",
        "alert_bg": "#fed7aa",
        "alert_text": "#ea580c",
        "lock_bg": "#7f1d1d",
        "lock_text": "#fef2f2"
    },

    # Application metadata
    "app_name": "Aviator Guard",
    "app_version": "1.0.0",
    "app_description": "Decision-Assist Desktop Overlay for Crash Games",

    # Compliance settings
    "show_disclaimer": True,
    "require_acknowledgment": True,
    "log_sessions": True,
    "data_retention_days": 30
}

RISK_PROFILE_SETTINGS = {
    "conservative": {
        "stop_loss_percent": 8,
        "loss_streak_limit": 2,
        "session_time_limit": 30,
        "description": "Maximum protection, lowest risk tolerance"
    },
    "balanced": {
        "stop_loss_percent": 10,
        "loss_streak_limit": 3,
        "session_time_limit": 45,
        "description": "Balanced protection and flexibility"
    },
    "aggressive": {
        "stop_loss_percent": 15,
        "loss_streak_limit": 4,
        "session_time_limit": 60,
        "description": "Moderate protection, higher risk tolerance"
    }
}

COMPLIANCE_TEXT = {
    "disclaimer": """
IMPORTANT DISCLAIMER

This software is a behavioral protection tool only. It does not:
• Predict game outcomes
• Guarantee wins or profits
• Interact with game servers
• Provide gambling strategies

This tool is designed to promote responsible gaming through:
• Stop-loss protection
• Tilt detection
• Behavioral coaching
• Session management

Gambling involves risk. Never bet more than you can afford to lose.
This software is not affiliated with any casino or gaming operator.
    """.strip(),

    "terms_summary": """
By using this software, you acknowledge that:
• You are responsible for your own gambling decisions
• This tool provides protection assistance only
• No outcomes or profits are guaranteed
• You will gamble responsibly within your means
    """.strip(),

    "responsible_gaming": """
If you or someone you know has a gambling problem:
• National Problem Gambling Helpline: 1-800-522-4700
• GamCare (UK): 0808 8020 133
• Gambling Therapy: gamblingtherapy.org
• Your local responsible gambling resources
    """.strip()
}

def get_default_config():
    """Return a copy of the default configuration"""
    import copy
    return copy.deepcopy(DEFAULT_CONFIG)

def validate_config(config: dict) -> tuple[bool, list]:
    """Validate configuration values"""
    errors = []

    # Validate numeric ranges
    if config.get("stop_loss_percent", 0) < 1 or config.get("stop_loss_percent", 0) > 50:
        errors.append("Stop-loss percentage must be between 1% and 50%")

    if config.get("loss_streak_limit", 0) < 1 or config.get("loss_streak_limit", 0) > 10:
        errors.append("Loss streak limit must be between 1 and 10")

    if config.get("session_time_limit", 0) < 10 or config.get("session_time_limit", 0) > 180:
        errors.append("Session time limit must be between 10 and 180 minutes")

    return len(errors) == 0, errors

def apply_risk_profile(config: dict, risk_profile: str) -> dict:
    """Apply risk profile settings to configuration"""
    if risk_profile in RISK_PROFILE_SETTINGS:
        profile_settings = RISK_PROFILE_SETTINGS[risk_profile]
        config.update(profile_settings)

    return config