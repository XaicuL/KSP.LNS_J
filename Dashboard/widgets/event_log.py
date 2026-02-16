"""
Mission Event Log Widget.
Color-coded scrolling log panel for flight events.
"""

from datetime import datetime
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QSizePolicy
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextCursor, QColor


# Level → color mapping
LEVEL_COLORS = {
    'NOMINAL': '#10b981',
    'WARNING': '#f59e0b',
    'CRITICAL': '#ff2d55',
    'SYSTEM': '#3b82f6',
    'INFO': '#94a3b8',
}


class EventLogWidget(QWidget):
    """
    Scrolling log panel showing all mission events with timestamps and color-coded severity.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.met_seconds = 0.0
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        title = QLabel("MISSION EVENT LOG")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 9px; color: #00d4ff; font-weight: bold; letter-spacing: 2px; padding: 2px 4px;")
        layout.addWidget(title)

        self.log_view = QTextEdit()
        self.log_view.setObjectName("event_log")
        self.log_view.setReadOnly(True)
        self.log_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        layout.addWidget(self.log_view)

    def update_met(self, met_seconds):
        """Update Mission Elapsed Time for timestamp display."""
        self.met_seconds = met_seconds

    def log_event(self, level, message):
        """Add a color-coded event to the log."""
        color = LEVEL_COLORS.get(level, '#94a3b8')

        # Format MET as T+HH:MM:SS
        met_h = int(self.met_seconds // 3600)
        met_m = int((self.met_seconds % 3600) // 60)
        met_s = int(self.met_seconds % 60)
        met_str = f"T+{met_h:02d}:{met_m:02d}:{met_s:02d}"

        timestamp = datetime.now().strftime("%H:%M:%S")

        html = (
            f'<span style="color: #475569;">[{met_str}]</span> '
            f'<span style="color: {color}; font-weight: bold;">[{level}]</span> '
            f'<span style="color: #e2e8f0;">{message}</span><br>'
        )

        self.log_view.moveCursor(QTextCursor.MoveOperation.End)
        self.log_view.insertHtml(html)
        self.log_view.moveCursor(QTextCursor.MoveOperation.End)
        self.log_view.ensureCursorVisible()
