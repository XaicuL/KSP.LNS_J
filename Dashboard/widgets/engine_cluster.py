"""
Engine Cluster Visualization Widget.
Displays 33 engines in concentric rings matching Raptor layout.
Per-engine status: active (green), reduced (amber), off (red), idle (gray).
"""

import math
from PyQt6.QtWidgets import QWidget, QSizePolicy
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainter, QColor, QFont, QRadialGradient, QPen


class EngineClusterWidget(QWidget):
    """
    Visual representation of a 33-engine cluster arranged in concentric rings.
    Ring layout: 1 center + 10 inner ring + 22 outer ring  (simplified)
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.engine_statuses = []  # List of dicts: {active, has_fuel, thrust_pct}
        self.setMinimumSize(180, 180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Pre-calculate engine positions (normalized 0-1 coords, centered at 0.5, 0.5)
        self._positions = self._generate_layout(33)

    def _generate_layout(self, n_engines):
        """Generate concentric ring positions for N engines."""
        positions = []
        if n_engines == 0:
            return positions

        # Center engine
        positions.append((0.5, 0.5))

        # Inner ring (up to 10 engines)
        inner_count = min(10, n_engines - 1)
        for i in range(inner_count):
            angle = 2 * math.pi * i / inner_count - math.pi / 2
            r = 0.22
            positions.append((0.5 + r * math.cos(angle), 0.5 + r * math.sin(angle)))

        # Outer ring (remaining engines)
        outer_count = max(0, n_engines - 1 - inner_count)
        for i in range(outer_count):
            angle = 2 * math.pi * i / outer_count - math.pi / 2
            r = 0.40
            positions.append((0.5 + r * math.cos(angle), 0.5 + r * math.sin(angle)))

        return positions

    def update_engines(self, engine_list):
        """Update engine statuses from telemetry data."""
        self.engine_statuses = engine_list
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        side = min(w, h)

        # Title
        painter.setPen(QColor("#00d4ff"))
        font = QFont("Menlo", 9, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(0, 0, w, 18, Qt.AlignmentFlag.AlignCenter, "ENGINE CLUSTER")

        # Draw outer boundary circle
        pen_boundary = QPen(QColor("#1e3a5f"))
        pen_boundary.setWidthF(1.0)
        painter.setPen(pen_boundary)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        center_x = w / 2
        center_y = h / 2 + 6
        painter.drawEllipse(QPointF(center_x, center_y), side * 0.46, side * 0.46)

        # Draw each engine
        n_engines = len(self._positions)
        engine_radius = max(5, side * 0.045)

        for i, (nx, ny) in enumerate(self._positions):
            x = (w - side) / 2 + nx * side
            y = (h - side) / 2 + ny * side + 6

            # Determine engine color
            if i < len(self.engine_statuses):
                eng = self.engine_statuses[i]
                if eng.get('active') and eng.get('has_fuel'):
                    thrust = eng.get('thrust_pct', 0)
                    if thrust > 0.8:
                        color = QColor("#10b981")  # Green — full thrust
                    elif thrust > 0.3:
                        color = QColor("#f59e0b")  # Amber — reduced
                    else:
                        color = QColor("#22c55e")  # Lighter green — low but active
                elif eng.get('active') and not eng.get('has_fuel'):
                    color = QColor("#ff2d55")  # Red — no fuel
                else:
                    color = QColor("#334155")  # Gray — inactive
            else:
                color = QColor("#1e293b")  # Dark — no data

            # Glow effect for active engines
            if i < len(self.engine_statuses) and self.engine_statuses[i].get('active', False):
                glow = QRadialGradient(QPointF(x, y), engine_radius * 2.5)
                glow.setColorAt(0, QColor(color.red(), color.green(), color.blue(), 60))
                glow.setColorAt(1, QColor(0, 0, 0, 0))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(glow)
                painter.drawEllipse(QPointF(x, y), engine_radius * 2.5, engine_radius * 2.5)

            # Engine dot
            engine_pen = QPen(color.darker(130))
            engine_pen.setWidthF(1.0)
            painter.setPen(engine_pen)
            painter.setBrush(color)
            painter.drawEllipse(QPointF(x, y), engine_radius, engine_radius)

        # Active engine count
        active_count = sum(1 for e in self.engine_statuses if e.get('active', False))
        total_count = len(self.engine_statuses) if self.engine_statuses else n_engines
        painter.setPen(QColor("#94a3b8"))
        font = QFont("Menlo", 8)
        painter.setFont(font)
        painter.drawText(0, h - 16, w, 16, Qt.AlignmentFlag.AlignCenter,
                         f"{active_count}/{total_count} ACTIVE")

        painter.end()
