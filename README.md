# Aviator Guard - Decision-Assist Desktop Overlay

**Ethical behavioral protection tool for crash games**

## Overview

Aviator Guard is a desktop overlay application that provides real-time behavioral protection and risk management for players of Aviator-style crash games. It acts as a "seatbelt for impulse control" without predicting outcomes or interfering with game mechanics.

## Key Features

### 🛡️ **Behavioral Protection**
- **Stop-loss enforcement** - Automatic session locks at configurable loss thresholds
- **Loss streak detection** - Mandatory breaks after consecutive losses
- **Anti-chase protection** - Prevents bet escalation after losses
- **Session time management** - Enforced breaks for healthy play patterns

### 🧠 **Tilt Detection**
- Real-time behavioral analysis
- Pattern recognition for emotional decision-making
- Escalating intervention based on risk level
- Conservative exit suggestions

### 📊 **Session Analytics**
- Bankroll tracking and peak/drawdown monitoring
- Win/loss streak analysis
- Decision time analysis
- Post-session comprehensive reporting

### ⚙️ **Customizable Protection**
- Three risk profiles: Conservative, Balanced, Aggressive
- Configurable thresholds and limits
- User-controlled settings with safety defaults

## Installation

### Requirements
- Python 3.10 or higher
- tkinter (included with Python)
- Windows/macOS/Linux desktop environment

### Setup
1. Clone or download the repository
2. Navigate to the aviator_guard directory
3. Run the application:
```bash
python main.py
```

### Optional Dependencies
For enhanced features, install optional packages:
```bash
pip install -r requirements.txt
```

## Usage

### 1. Pre-Session Setup
- Set starting bankroll amount
- Choose risk profile (Conservative/Balanced/Aggressive)
- Configure protection settings
- Review disclaimer and start protected session

### 2. Active Session Monitoring
- Always-visible overlay displays key metrics
- Real-time tilt state monitoring
- Conservative exit suggestions
- Automatic warnings and interventions

### 3. Rule Enforcement
- **Yellow warnings** - Dismissible notifications
- **Orange alerts** - Sticky tilt notifications requiring acknowledgment
- **Red lock screens** - Non-overridable protection with countdown timers

### 4. Post-Session Analytics
- Comprehensive session summary
- Performance metrics and patterns
- Behavioral analysis and recommendations

## Architecture

```
aviator_guard/
├── main.py          # Application entry point and controller
├── session.py       # Session state and bankroll management
├── rules.py         # Rule engine and enforcement
├── tilt.py          # Tilt detection and analysis
├── ui.py            # User interface components
├── config.py        # Configuration and settings
└── requirements.txt # Dependencies
```

## Rule System

### Hard Rules (Non-Overridable)
- **Stop-Loss**: 10% drawdown (default) → 15-minute lock
- **Loss Streak**: 3 consecutive losses → 10-minute break
- **Anti-Chase**: 2x+ bet escalation after loss → 5-minute cooldown
- **Session Time**: 45-minute limit → 10-minute mandatory break
- **Bankroll Depletion**: <5% remaining → 60-minute lock

### Tilt Detection Algorithm
```python
score = 0
if consecutive_losses >= 2: score += 2
if bet_escalation > 1.5 after loss: score += 3
if avg_decision_time < 3 seconds: score += 1
if warnings_ignored > 0: score += 2

States: CALM (0-2) → CAUTION (3-4) → WARNING (5-6) → TILT (7+)
```

### Exit Suggestions
- **CALM**: Cash out at 1.5x
- **CAUTION**: Cash out at 1.3x
- **WARNING**: Cash out at 1.2x
- **TILT**: Do not play - take a break

## Ethical Framework

### ✅ **What It Does**
- Tracks user-entered data only
- Provides behavioral coaching
- Enforces protection rules
- Promotes responsible gaming

### ❌ **What It Does NOT Do**
- Predict crash outcomes
- Access casino servers or APIs
- Manipulate game data
- Guarantee wins or profits
- Encourage risky behavior

## Compliance

- **Legal**: Does not interact with game mechanics
- **Ethical**: Promotes responsible gaming practices
- **Transparent**: All rules and calculations are explainable
- **Safe**: No data collection or server communication

## Configuration

Default settings can be customized in `config.py`:

```python
DEFAULT_CONFIG = {
    "stop_loss_percent": 10,
    "loss_streak_limit": 3,
    "session_time_limit": 45,
    # ... more settings
}
```

## Future Enhancements

- [ ] Advanced analytics dashboard
- [ ] Multiple session comparison
- [ ] Export session data
- [ ] Custom alert sounds
- [ ] White-label customization
- [ ] Mobile companion app

## License

Proprietary software for responsible gaming protection.

## Disclaimer

This software is a behavioral protection tool only. It does not predict outcomes, guarantee wins, or provide gambling strategies. Gambling involves risk - never bet more than you can afford to lose.

## Support

For questions about responsible gaming:
- National Problem Gambling Helpline: 1-800-522-4700
- GamCare (UK): 0808 8020 133
- Gambling Therapy: [gamblingtherapy.org](https://gamblingtherapy.org)
