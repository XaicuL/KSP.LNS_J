"""
Global QSS (Qt Style Sheet) for the GNC Flight Dashboard.
High-contrast aerospace theme for technical monitoring.
"""

# Color Palette
BG_PRIMARY = "#0a0e17"
BG_SECONDARY = "#111827"
BG_PANEL = "#1a2332"
BG_WIDGET = "#0f1923"
BORDER_COLOR = "#1e3a5f"
ACCENT_CYAN = "#00d4ff"
ACCENT_BLUE = "#3b82f6"
TEXT_PRIMARY = "#e2e8f0"
TEXT_SECONDARY = "#94a3b8"
TEXT_DIM = "#475569"
WARNING_AMBER = "#f59e0b"
WARNING_ORANGE = "#ff6b35"
CRITICAL_RED = "#ff2d55"
NOMINAL_GREEN = "#10b981"
STAGE_YELLOW = "#eab308"

GLOBAL_STYLESHEET = f"""
QMainWindow {{
    background-color: {BG_PRIMARY};
}}

QWidget {{
    color: {TEXT_PRIMARY};
    font-family: 'Menlo', 'Courier New', monospace;
    font-size: 12px;
}}

QFrame#panel {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
}}

QLabel {{
    color: {TEXT_SECONDARY};
    background: transparent;
}}

QLabel#title {{
    color: {ACCENT_CYAN};
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
    text-transform: uppercase;
}}

QLabel#value {{
    color: {TEXT_PRIMARY};
    font-size: 28px;
    font-weight: bold;
    font-family: 'Menlo', monospace;
}}

QLabel#unit {{
    color: {TEXT_DIM};
    font-size: 10px;
}}

QLabel#header {{
    color: {ACCENT_CYAN};
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 3px;
    padding: 4px 0px;
}}

QPushButton {{
    background-color: {BG_WIDGET};
    color: {TEXT_PRIMARY};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 12px;
}}

QPushButton:hover {{
    background-color: {BG_PANEL};
    border-color: {ACCENT_CYAN};
}}

QPushButton:pressed {{
    background-color: {ACCENT_BLUE};
}}

QPushButton#stage_btn {{
    background-color: #1a1a00;
    border: 2px solid {STAGE_YELLOW};
    color: {STAGE_YELLOW};
    font-size: 14px;
    font-weight: bold;
    padding: 12px;
    min-height: 40px;
}}

QPushButton#stage_btn:hover {{
    background-color: #2a2a00;
}}

QPushButton#stage_btn:pressed {{
    background-color: {STAGE_YELLOW};
    color: {BG_PRIMARY};
}}

QPushButton#abort_btn {{
    background-color: #2d0011;
    border: 2px solid {CRITICAL_RED};
    color: {CRITICAL_RED};
    font-size: 16px;
    font-weight: bold;
    padding: 12px;
    min-height: 50px;
}}

QPushButton#abort_btn:hover {{
    background-color: #4d001a;
}}

QPushButton#abort_btn:pressed {{
    background-color: {CRITICAL_RED};
    color: white;
}}

QPushButton#toggle_btn {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    color: {TEXT_SECONDARY};
    padding: 6px 12px;
    font-size: 11px;
}}

QPushButton#toggle_btn:checked {{
    background-color: #002a1a;
    border-color: {NOMINAL_GREEN};
    color: {NOMINAL_GREEN};
}}

QTextEdit#event_log {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    border-radius: 4px;
    color: {TEXT_SECONDARY};
    font-family: 'Menlo', monospace;
    font-size: 11px;
    padding: 6px;
}}

QSlider::groove:vertical {{
    background: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    width: 30px;
    border-radius: 4px;
}}

QSlider::handle:vertical {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {ACCENT_CYAN}, stop:1 {ACCENT_BLUE});
    border: 1px solid {ACCENT_CYAN};
    height: 20px;
    margin: 0 -4px;
    border-radius: 4px;
}}

QSlider::sub-page:vertical {{
    background: {BG_WIDGET};
}}

QSlider::add-page:vertical {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {ACCENT_BLUE}, stop:1 transparent);
    border-radius: 4px;
}}

QProgressBar {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    border-radius: 3px;
    text-align: center;
    color: {TEXT_PRIMARY};
    font-size: 10px;
}}

QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {ACCENT_BLUE}, stop:1 {ACCENT_CYAN});
    border-radius: 2px;
}}
"""
