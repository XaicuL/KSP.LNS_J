"""
MainWindow — Integrated GNC Flight Dashboard Interface
Full mission control interface with 4-column layout.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QFrame, QLabel, QPushButton, QGridLayout, QSizePolicy, QSplitter
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from Dashboard.styles import GLOBAL_STYLESHEET
from Dashboard.widgets.gauges import ArcGauge, LinearGauge, DigitalReadout
from Dashboard.widgets.engine_cluster import EngineClusterWidget
from Dashboard.widgets.throttle_control import ThrottleControl
from Dashboard.widgets.event_log import EventLogWidget


class MainWindow(QMainWindow):
    """
    Primary flight display window.
    Layout: Vehicle Status | Primary Flight Display | Orbital Info | Controls
    Bottom: Mission Event Log
    """

    def __init__(self, telemetry_thread):
        super().__init__()
        self.tm = telemetry_thread
        self.setWindowTitle("LNS_J — GNC Flight Dashboard")
        self.setStyleSheet(GLOBAL_STYLESHEET)
        self.setMinimumSize(1400, 800)

        # Connect signals
        self.tm.telemetry_update.connect(self._on_telemetry)
        self.tm.connection_status.connect(self._on_connection_status)
        self.tm.event.connect(self._on_event)

        self._build_ui()

        # Animation timer for gauge smoothing
        self._anim_timer = QTimer()
        self._anim_timer.timeout.connect(self._animate_gauges)
        self._anim_timer.start(50)  # 20 FPS visual refresh

        self._latest_telemetry = {}

    # ─────────────────────────── UI Construction ───────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(8, 8, 8, 8)
        root_layout.setSpacing(6)

        # Top bar: Logo + Mission Clock + Connection Status
        top_bar = self._build_top_bar()
        root_layout.addWidget(top_bar)

        # Main content: 4-column layout
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        splitter.addWidget(self._build_vehicle_panel())
        splitter.addWidget(self._build_pfd_panel())
        splitter.addWidget(self._build_orbital_panel())
        splitter.addWidget(self._build_control_panel())

        splitter.setSizes([250, 450, 300, 130])
        root_layout.addWidget(splitter, stretch=1)

        # Bottom: Event Log
        self.event_log = EventLogWidget()
        self.event_log.setMaximumHeight(180)
        root_layout.addWidget(self.event_log)

    # ─── Top Bar ───
    def _build_top_bar(self):
        frame = QFrame()
        frame.setObjectName("panel")
        frame.setMaximumHeight(50)
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(12, 4, 12, 4)

        # Logo
        logo = QLabel("◆ LNS_J")
        logo.setStyleSheet("font-size: 16px; font-weight: bold; color: #00d4ff; letter-spacing: 3px;")
        layout.addWidget(logo)

        # Mission ID
        mission_id = QLabel("MISSION: STARSHIP LEO INSERTION")
        mission_id.setStyleSheet("font-size: 10px; color: #94a3b8; letter-spacing: 2px;")
        layout.addWidget(mission_id)

        layout.addStretch()

        # MET Clock
        self.lbl_met = QLabel("T+ 00:00:00")
        self.lbl_met.setStyleSheet("font-size: 20px; font-weight: bold; color: #e2e8f0; font-family: 'Menlo', monospace;")
        layout.addWidget(self.lbl_met)

        layout.addStretch()

        # Connection status
        self.lbl_conn = QLabel("● DISCONNECTED")
        self.lbl_conn.setStyleSheet("font-size: 10px; color: #ff2d55; font-weight: bold;")
        layout.addWidget(self.lbl_conn)

        return frame

    # ─── Column 1: Vehicle Status ───
    def _build_vehicle_panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        header = QLabel("VEHICLE STATUS")
        header.setObjectName("header")
        layout.addWidget(header)

        # Engine Cluster
        self.engine_cluster = EngineClusterWidget()
        layout.addWidget(self.engine_cluster, stretch=2)

        # Propellant Tanks
        tank_label = QLabel("PROPELLANT")
        tank_label.setObjectName("title")
        tank_label.setStyleSheet("font-size: 9px; color: #00d4ff; font-weight: bold; letter-spacing: 2px; padding-top: 4px;")
        layout.addWidget(tank_label)

        tank_row = QHBoxLayout()
        self.tank_gauges = {}
        for name in ["LqdOx", "LqdMet", "LqdH2", "Kerosene"]:
            gauge = LinearGauge(title=name)
            self.tank_gauges[name] = gauge
            tank_row.addWidget(gauge)
        layout.addLayout(tank_row, stretch=1)

        # Mass & TWR
        self.readout_mass = DigitalReadout("MASS", "kg", decimals=0)
        layout.addWidget(self.readout_mass)

        self.readout_twr = DigitalReadout("TWR", "", decimals=2)
        layout.addWidget(self.readout_twr)

        return frame

    # ─── Column 2: Primary Flight Display ───
    def _build_pfd_panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        header = QLabel("PRIMARY FLIGHT DISPLAY")
        header.setObjectName("header")
        layout.addWidget(header)

        # Main gauges in a grid
        gauge_grid = QGridLayout()
        gauge_grid.setSpacing(4)

        self.gauge_alt = ArcGauge("ALTITUDE", "m", 0, 200000, [
            (0.35, "#10b981"), (0.7, "#3b82f6"), (1.0, "#00d4ff")
        ])
        self.gauge_speed = ArcGauge("VELOCITY", "m/s", 0, 8000, [
            (0.5, "#10b981"), (0.8, "#f59e0b"), (1.0, "#ff6b35")
        ])
        self.gauge_q = ArcGauge("DYN PRESSURE", "Pa", 0, 50000, [
            (0.6, "#10b981"), (0.85, "#f59e0b"), (1.0, "#ff2d55")
        ])

        gauge_grid.addWidget(self.gauge_alt, 0, 0)
        gauge_grid.addWidget(self.gauge_speed, 0, 1)
        gauge_grid.addWidget(self.gauge_q, 1, 0)

        # G-Force gauge
        self.gauge_g = ArcGauge("G-FORCE", "G", 0, 6, [
            (0.5, "#10b981"), (0.75, "#f59e0b"), (1.0, "#ff2d55")
        ])
        gauge_grid.addWidget(self.gauge_g, 1, 1)

        layout.addLayout(gauge_grid, stretch=1)

        # Attitude readings
        att_layout = QHBoxLayout()
        self.readout_pitch = DigitalReadout("PITCH", "°", decimals=1)
        self.readout_heading = DigitalReadout("HEADING", "°", decimals=1)
        self.readout_roll = DigitalReadout("ROLL", "°", decimals=1)
        att_layout.addWidget(self.readout_pitch)
        att_layout.addWidget(self.readout_heading)
        att_layout.addWidget(self.readout_roll)
        layout.addLayout(att_layout)

        # Vertical / Horizontal speed
        speed_layout = QHBoxLayout()
        self.readout_vspeed = DigitalReadout("V-SPEED", "m/s", decimals=1)
        self.readout_hspeed = DigitalReadout("H-SPEED", "m/s", decimals=1)
        speed_layout.addWidget(self.readout_vspeed)
        speed_layout.addWidget(self.readout_hspeed)
        layout.addLayout(speed_layout)

        return frame

    # ─── Column 3: Orbital Info ───
    def _build_orbital_panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        header = QLabel("ORBITAL PARAMETERS")
        header.setObjectName("header")
        layout.addWidget(header)

        self.readout_apo = DigitalReadout("APOAPSIS", "km", decimals=1)
        self.readout_peri = DigitalReadout("PERIAPSIS", "km", decimals=1)
        self.readout_tta = DigitalReadout("TIME TO APO", "s", decimals=0)
        self.readout_inc = DigitalReadout("INCLINATION", "°", decimals=2)
        self.readout_ecc = DigitalReadout("ECCENTRICITY", "", decimals=4)
        self.readout_period = DigitalReadout("ORB PERIOD", "min", decimals=1)
        self.readout_thrust_total = DigitalReadout("THRUST", "kN", decimals=0)

        layout.addWidget(self.readout_apo)
        layout.addWidget(self.readout_peri)
        layout.addWidget(self.readout_tta)
        layout.addWidget(self.readout_inc)
        layout.addWidget(self.readout_ecc)
        layout.addWidget(self.readout_period)
        layout.addStretch()
        layout.addWidget(self.readout_thrust_total)

        return frame

    # ─── Column 4: Controls ───
    def _build_control_panel(self):
        frame = QFrame()
        frame.setObjectName("panel")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        header = QLabel("CONTROLS")
        header.setObjectName("header")
        layout.addWidget(header)

        # Throttle
        self.throttle = ThrottleControl()
        self.throttle.throttle_changed.connect(self._on_throttle_changed)
        layout.addWidget(self.throttle, stretch=1)

        # SAS / RCS toggles
        toggle_layout = QHBoxLayout()

        self.btn_sas = QPushButton("SAS")
        self.btn_sas.setObjectName("toggle_btn")
        self.btn_sas.setCheckable(True)
        self.btn_sas.clicked.connect(lambda: self.tm.send_command('sas'))
        toggle_layout.addWidget(self.btn_sas)

        self.btn_rcs = QPushButton("RCS")
        self.btn_rcs.setObjectName("toggle_btn")
        self.btn_rcs.setCheckable(True)
        self.btn_rcs.clicked.connect(lambda: self.tm.send_command('rcs'))
        toggle_layout.addWidget(self.btn_rcs)

        layout.addLayout(toggle_layout)

        # Stage button
        self.btn_stage = QPushButton("◀ STAGE ▶")
        self.btn_stage.setObjectName("stage_btn")
        self.btn_stage.clicked.connect(lambda: self.tm.send_command('stage'))
        layout.addWidget(self.btn_stage)

        # Abort button
        self.btn_abort = QPushButton("⚠ ABORT ⚠")
        self.btn_abort.setObjectName("abort_btn")
        self.btn_abort.clicked.connect(self._on_abort_clicked)
        layout.addWidget(self.btn_abort)

        return frame

    # ─────────────────────────── Signal Handlers ───────────────────────────

    def _on_telemetry(self, data):
        """Store latest telemetry for animation timer to consume."""
        self._latest_telemetry = data

    def _animate_gauges(self):
        """Called by QTimer at 20 FPS — smoothly updates all widgets."""
        data = self._latest_telemetry
        if not data:
            return

        # MET Clock
        met = data.get('met', 0)
        h = int(met // 3600)
        m = int((met % 3600) // 60)
        s = int(met % 60)
        self.lbl_met.setText(f"T+ {h:02d}:{m:02d}:{s:02d}")
        self.event_log.update_met(met)

        # Primary Flight Display
        self.gauge_alt.set_value(data.get('altitude', 0))
        self.gauge_speed.set_value(data.get('speed', 0))
        self.gauge_q.set_value(data.get('dynamic_pressure', 0))
        self.gauge_g.set_value(data.get('g_force', 0))

        self.readout_pitch.set_value(data.get('pitch', 0))
        self.readout_heading.set_value(data.get('heading', 0))
        self.readout_roll.set_value(data.get('roll', 0))
        self.readout_vspeed.set_value(data.get('vertical_speed', 0))
        self.readout_hspeed.set_value(data.get('horizontal_speed', 0))

        # Vehicle Status
        self.engine_cluster.update_engines(data.get('engines', []))
        self.readout_mass.set_value(data.get('mass', 0))
        self.readout_twr.set_value(data.get('twr', 0))

        # Propellant tanks
        propellants = data.get('propellants', {})
        for name, gauge in self.tank_gauges.items():
            if name in propellants:
                p = propellants[name]
                level = p['amount'] / p['max'] if p['max'] > 0 else 0
                gauge.set_level(level)
            else:
                gauge.set_level(0)

        # Orbital parameters
        self.readout_apo.set_value(data.get('apoapsis', 0) / 1000)   # m → km
        self.readout_peri.set_value(data.get('periapsis', 0) / 1000)
        self.readout_tta.set_value(data.get('time_to_apoapsis', 0))
        self.readout_inc.set_value(data.get('inclination', 0))
        self.readout_ecc.set_value(data.get('eccentricity', 0))
        self.readout_period.set_value(data.get('period', 0) / 60)    # s → min
        self.readout_thrust_total.set_value(data.get('thrust', 0) / 1000)  # N → kN

        # Throttle display
        self.throttle.set_throttle_display(
            data.get('throttle', 0),
            data.get('thrust', 0) / 1000
        )

        # SAS/RCS toggle states
        self.btn_sas.setChecked(data.get('sas', False))
        self.btn_rcs.setChecked(data.get('rcs', False))

    def _on_connection_status(self, status):
        if status == 'connected':
            self.lbl_conn.setText("● CONNECTED")
            self.lbl_conn.setStyleSheet("font-size: 10px; color: #10b981; font-weight: bold;")
        elif status == 'connecting':
            self.lbl_conn.setText("● CONNECTING...")
            self.lbl_conn.setStyleSheet("font-size: 10px; color: #f59e0b; font-weight: bold;")
        else:
            self.lbl_conn.setText("● DISCONNECTED")
            self.lbl_conn.setStyleSheet("font-size: 10px; color: #ff2d55; font-weight: bold;")

    def _on_event(self, level, message):
        self.event_log.log_event(level, message)

    def _on_throttle_changed(self, value):
        self.tm.send_command('set_throttle', value=value)

    def _on_abort_clicked(self):
        """Double-confirmation for abort command."""
        self.tm.send_command('abort')

    def closeEvent(self, event):
        """Clean shutdown."""
        self.tm.stop()
        event.accept()
