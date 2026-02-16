"""
Custom Gauge Widgets for the GNC Dashboard.
ArcGauge — Circular gauge with animated needle and color zones.
LinearGauge — Vertical bar for propellant levels.
DigitalReadout — Large numeric display with label.
"""

import math
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy
from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QConicalGradient, QRadialGradient, QLinearGradient


class ArcGauge(QWidget):
    """
    Circular arc gauge with sweep needle, value display, and color zones.
    Mimics aerospace instrumentation (altitude, velocity, dynamic pressure).
    """

    def __init__(self, title="", unit="", min_val=0, max_val=100,
                 zones=None, parent=None):
        super().__init__(parent)
        self.title = title
        self.unit = unit
        self.min_val = min_val
        self.max_val = max_val
        self.current_val = 0
        self.target_val = 0

        # Color zones: list of (threshold_pct, color)
        # Default: green 0-60%, yellow 60-85%, red 85-100%
        # Accept both QColor and string
        processed_zones = []
        raw_zones = zones or [
            (0.60, "#10b981"),
            (0.85, "#f59e0b"),
            (1.00, "#ff2d55"),
        ]
        for threshold, color in raw_zones:
            if isinstance(color, str):
                color = QColor(color)
            processed_zones.append((threshold, color))
        self.zones = processed_zones

        self.setMinimumSize(160, 160)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_value(self, value):
        self.target_val = max(self.min_val, min(self.max_val, value))
        # Smooth interpolation
        self.current_val += (self.target_val - self.current_val) * 0.3
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        side = min(w, h)
        margin = 12
        cx, cy = w / 2, h / 2

        # Arc parameters
        arc_rect = QRectF(cx - side/2 + margin, cy - side/2 + margin,
                          side - 2*margin, side - 2*margin)
        start_angle = 225  # degrees (bottom-left)
        span_angle = -270  # sweep clockwise 270°

        # Background arc (dark track)
        pen = QPen(QColor("#1e293b"))
        pen.setWidthF(8.0)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(arc_rect, start_angle * 16, span_angle * 16)

        # Value arc (colored)
        if self.max_val > self.min_val:
            pct = (self.current_val - self.min_val) / (self.max_val - self.min_val)
        else:
            pct = 0
        pct = max(0, min(1, pct))

        # Determine color from zones
        arc_color = QColor("#10b981")
        for threshold, color in self.zones:
            if pct <= threshold:
                arc_color = color
                break
            arc_color = color  # Last zone color

        pen = QPen(arc_color)
        pen.setWidthF(8.0)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        value_span = span_angle * pct
        painter.drawArc(arc_rect, start_angle * 16, int(value_span * 16))

        # Glow effect on the arc tip
        needle_angle_deg = start_angle + span_angle * pct
        needle_angle_rad = math.radians(needle_angle_deg)
        r = (side - 2*margin) / 2
        tip_x = cx + r * math.cos(needle_angle_rad)
        tip_y = cy - r * math.sin(needle_angle_rad)

        glow = QRadialGradient(QPointF(tip_x, tip_y), 12)
        glow.setColorAt(0, QColor(arc_color.red(), arc_color.green(), arc_color.blue(), 180))
        glow.setColorAt(1, QColor(arc_color.red(), arc_color.green(), arc_color.blue(), 0))
        painter.setPen(Qt.PenCapStyle.RoundCap if False else Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(QPointF(tip_x, tip_y), 10, 10)

        # Value text (center)
        painter.setPen(QColor("#e2e8f0"))
        font = QFont("Menlo", max(14, side // 7), QFont.Weight.Bold)
        painter.setFont(font)
        display_val = self._format_value(self.current_val)
        painter.drawText(arc_rect, Qt.AlignmentFlag.AlignCenter, display_val)

        # Unit text (below value)
        painter.setPen(QColor("#475569"))
        font = QFont("Menlo", max(8, side // 16))
        painter.setFont(font)
        unit_rect = QRectF(arc_rect.x(), arc_rect.y() + side * 0.22,
                           arc_rect.width(), arc_rect.height())
        painter.drawText(unit_rect, Qt.AlignmentFlag.AlignCenter, self.unit)

        # Title text (above arc)
        painter.setPen(QColor("#00d4ff"))
        font = QFont("Menlo", max(7, side // 20), QFont.Weight.Bold)
        painter.setFont(font)
        title_rect = QRectF(0, 4, w, 20)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                         self.title.upper())

        painter.end()

    def _format_value(self, val):
        if abs(val) >= 1_000_000:
            return f"{val/1_000_000:.1f}M"
        elif abs(val) >= 10_000:
            return f"{val/1_000:.1f}k"
        elif abs(val) >= 100:
            return f"{val:.0f}"
        elif abs(val) >= 1:
            return f"{val:.1f}"
        else:
            return f"{val:.2f}"


class LinearGauge(QWidget):
    """
    Vertical bar gauge for propellant levels.
    Shows fill level with gradient color and percentage label.
    """

    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.title = title
        self.level = 0.0  # 0.0 to 1.0
        self.setMinimumSize(40, 100)
        self.setMaximumWidth(55)

    def set_level(self, pct):
        self.level = max(0, min(1, pct))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # Title
        painter.setPen(QColor("#00d4ff"))
        font = QFont("Menlo", 7, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRectF(0, 0, w, 14), Qt.AlignmentFlag.AlignCenter,
                         self.title[:6].upper())

        # Tank outline
        tank_x = w * 0.2
        tank_y = 18
        tank_w = w * 0.6
        tank_h = h - 36

        pen_outline = QPen(QColor("#1e3a5f"))
        pen_outline.setWidthF(1.0)
        painter.setPen(pen_outline)
        painter.setBrush(QColor("#0f1923"))
        painter.drawRoundedRect(QRectF(tank_x, tank_y, tank_w, tank_h), 3, 3)

        # Fill level
        fill_h = tank_h * self.level
        fill_y = tank_y + tank_h - fill_h

        if self.level > 0.01:
            grad = QLinearGradient(tank_x, fill_y, tank_x, fill_y + fill_h)
            if self.level > 0.3:
                grad.setColorAt(0, QColor("#3b82f6"))
                grad.setColorAt(1, QColor("#00d4ff"))
            elif self.level > 0.1:
                grad.setColorAt(0, QColor("#f59e0b"))
                grad.setColorAt(1, QColor("#ff6b35"))
            else:
                grad.setColorAt(0, QColor("#ff2d55"))
                grad.setColorAt(1, QColor("#ff6b35"))

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(grad)
            painter.drawRoundedRect(QRectF(tank_x + 1, fill_y, tank_w - 2, fill_h), 2, 2)

        # Percentage text
        painter.setPen(QColor("#e2e8f0"))
        font = QFont("Menlo", 8, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRectF(0, h - 16, w, 16), Qt.AlignmentFlag.AlignCenter,
                         f"{self.level*100:.0f}%")

        painter.end()


class DigitalReadout(QWidget):
    """
    Large numeric display with label and unit.
    Used for orbital parameters, mass, etc.
    """

    def __init__(self, title="", unit="", decimals=1, parent=None):
        super().__init__(parent)
        self.title_text = title
        self.unit_text = unit
        self.decimals = decimals
        self.value = 0.0

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(0)

        self.lbl_title = QLabel(title.upper())
        self.lbl_title.setObjectName("title")
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.lbl_title.setStyleSheet("font-size: 9px; color: #00d4ff; letter-spacing: 1px;")

        self.lbl_value = QLabel("0")
        self.lbl_value.setObjectName("value")
        self.lbl_value.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.lbl_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #e2e8f0; font-family: 'Menlo', monospace;")

        self.lbl_unit = QLabel(unit)
        self.lbl_unit.setObjectName("unit")
        self.lbl_unit.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.lbl_unit.setStyleSheet("font-size: 9px; color: #475569;")

        layout.addWidget(self.lbl_title)
        layout.addWidget(self.lbl_value)
        layout.addWidget(self.lbl_unit)

    def set_value(self, val):
        self.value = val
        if abs(val) >= 1_000_000:
            display = f"{val/1_000_000:,.{self.decimals}f}M"
        elif abs(val) >= 1_000:
            display = f"{val/1_000:,.{self.decimals}f}k"
        else:
            display = f"{val:,.{self.decimals}f}"
        self.lbl_value.setText(display)
