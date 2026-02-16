"""
Throttle Control Widget.
Vertical slider styled as a physical throttle lever with live readout.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSlider, QSizePolicy
from PyQt6.QtCore import Qt, pyqtSignal


class ThrottleControl(QWidget):
    """
    Custom vertical throttle slider with percentage and thrust readout.
    Emits throttle_changed(float) signal when user adjusts the slider.
    """

    throttle_changed = pyqtSignal(float)  # 0.0 - 1.0

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_thrust_kn = 0.0
        self.setMaximumWidth(100)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Title
        title = QLabel("THROTTLE")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 9px; color: #00d4ff; font-weight: bold; letter-spacing: 2px;")
        layout.addWidget(title)

        # Percentage label
        self.lbl_pct = QLabel("0%")
        self.lbl_pct.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_pct.setStyleSheet("font-size: 24px; font-weight: bold; color: #e2e8f0; font-family: 'Menlo', monospace;")
        layout.addWidget(self.lbl_pct)

        # Slider
        self.slider = QSlider(Qt.Orientation.Vertical)
        self.slider.setRange(0, 100)
        self.slider.setValue(0)
        self.slider.setTickPosition(QSlider.TickPosition.TicksBothSides)
        self.slider.setTickInterval(10)
        self.slider.setMinimumHeight(200)
        self.slider.valueChanged.connect(self._on_slider_changed)
        layout.addWidget(self.slider, stretch=1)

        # Thrust readout
        self.lbl_thrust = QLabel("0 kN")
        self.lbl_thrust.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_thrust.setStyleSheet("font-size: 10px; color: #94a3b8; font-family: 'Menlo', monospace;")
        layout.addWidget(self.lbl_thrust)

    def _on_slider_changed(self, value):
        pct = value / 100.0
        self.lbl_pct.setText(f"{value}%")
        self.throttle_changed.emit(pct)

    def set_throttle_display(self, throttle_pct, thrust_kn):
        """
        Update display from telemetry (does NOT emit signal to avoid feedback loop).
        """
        self.current_thrust_kn = thrust_kn
        self.lbl_thrust.setText(f"{thrust_kn:,.0f} kN")

        # Update slider position only if user is not currently dragging
        if not self.slider.isSliderDown():
            self.slider.blockSignals(True)
            self.slider.setValue(int(throttle_pct * 100))
            self.slider.blockSignals(False)
            self.lbl_pct.setText(f"{int(throttle_pct * 100)}%")
