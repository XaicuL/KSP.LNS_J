"""
TelemetryThread — kRPC Data Aggregation & Control Relay
Runs in a separate QThread to avoid blocking the GUI.
Polls kRPC streams at ~20Hz and emits telemetry_update signal.
"""

import time
import queue
from PyQt6.QtCore import QThread, pyqtSignal


class TelemetryThread(QThread):
    """
    Background thread that continuously reads telemetry from kRPC
    and relays control commands from the GUI to the vessel.
    """

    telemetry_update = pyqtSignal(dict)   # Emitted at ~20Hz with full telemetry snapshot
    connection_status = pyqtSignal(str)    # 'connected', 'disconnected', 'error'
    event = pyqtSignal(str, str)           # (level, message) — for the event log

    def __init__(self, parent=None):
        super().__init__(parent)
        self.command_queue = queue.Queue()
        self._running = True
        self.conn = None
        self.vessel = None

    def run(self):
        """Main thread loop: connect → poll → emit."""
        # Attempt kRPC connection
        try:
            import krpc
            self.connection_status.emit('connecting')
            self.conn = krpc.connect(name='LNS_J_GNC_Dashboard')
            self.vessel = self.conn.space_center.active_vessel
            self.connection_status.emit('connected')
            self.event.emit('NOMINAL', f'kRPC Connected. Vehicle: {self.vessel.name}')
        except Exception as e:
            self.connection_status.emit('disconnected')
            self.event.emit('CRITICAL', f'kRPC Connection Failed: {e}')
            # Run in demo mode with zeroed data
            self._run_demo_mode()
            return

        # Setup telemetry streams for performance
        try:
            ref_frame = self.vessel.orbit.body.reference_frame
            flight_surface = self.vessel.flight()
            flight_orbital = self.vessel.flight(ref_frame)

            s_alt = self.conn.add_stream(getattr, flight_surface, 'mean_altitude')
            s_speed = self.conn.add_stream(getattr, flight_orbital, 'speed')
            s_vspeed = self.conn.add_stream(getattr, flight_surface, 'vertical_speed')
            s_hspeed = self.conn.add_stream(getattr, flight_surface, 'horizontal_speed')
            s_q = self.conn.add_stream(getattr, flight_surface, 'dynamic_pressure')
            s_g = self.conn.add_stream(getattr, flight_surface, 'g_force')
            s_pitch = self.conn.add_stream(getattr, flight_surface, 'pitch')
            s_heading = self.conn.add_stream(getattr, flight_surface, 'heading')
            s_roll = self.conn.add_stream(getattr, flight_surface, 'roll')
            s_throttle = self.conn.add_stream(getattr, self.vessel.control, 'throttle')
            s_thrust = self.conn.add_stream(getattr, self.vessel, 'thrust')
            s_mass = self.conn.add_stream(getattr, self.vessel, 'mass')
            s_met = self.conn.add_stream(getattr, self.vessel, 'met')

            # Orbital streams
            s_apo = self.conn.add_stream(getattr, self.vessel.orbit, 'apoapsis_altitude')
            s_peri = self.conn.add_stream(getattr, self.vessel.orbit, 'periapsis_altitude')
            s_tta = self.conn.add_stream(getattr, self.vessel.orbit, 'time_to_apoapsis')
            s_inc = self.conn.add_stream(getattr, self.vessel.orbit, 'inclination')
            s_ecc = self.conn.add_stream(getattr, self.vessel.orbit, 'eccentricity')
            s_period = self.conn.add_stream(getattr, self.vessel.orbit, 'period')
        except Exception as e:
            self.event.emit('WARNING', f'Stream Setup Error: {e}')
            self._run_demo_mode()
            return

        self.event.emit('NOMINAL', 'Telemetry Streams Established. Polling Active.')

        # Tracking for event detection
        prev_stage_count = self.vessel.control.current_stage
        max_q_announced = False

        # Main polling loop
        while self._running:
            try:
                # Process any pending commands from the GUI
                self._process_commands()

                # Read all telemetry
                thrust = s_thrust()
                mass = s_mass()
                gravity = self.vessel.orbit.body.surface_gravity
                twr = thrust / (mass * gravity) if (mass * gravity) > 0 else 0.0

                dyn_pressure = s_q()

                # Engine status
                engines = []
                for engine in self.vessel.parts.engines:
                    engines.append({
                        'active': engine.active,
                        'has_fuel': engine.has_fuel,
                        'thrust_pct': engine.thrust / engine.max_thrust if engine.max_thrust > 0 else 0,
                    })

                # Propellant levels
                propellants = {}
                for res in self.vessel.resources.all:
                    if res.name not in propellants:
                        propellants[res.name] = {'amount': 0, 'max': 0}
                    propellants[res.name]['amount'] += res.amount
                    propellants[res.name]['max'] += res.max

                telemetry = {
                    'altitude': s_alt(),
                    'speed': s_speed(),
                    'vertical_speed': s_vspeed(),
                    'horizontal_speed': s_hspeed(),
                    'dynamic_pressure': dyn_pressure,
                    'g_force': s_g(),
                    'pitch': s_pitch(),
                    'heading': s_heading(),
                    'roll': s_roll(),
                    'throttle': s_throttle(),
                    'thrust': thrust,
                    'twr': twr,
                    'mass': mass,
                    'met': s_met(),
                    'apoapsis': s_apo(),
                    'periapsis': s_peri(),
                    'time_to_apoapsis': s_tta(),
                    'inclination': s_inc(),
                    'eccentricity': s_ecc(),
                    'period': s_period(),
                    'engines': engines,
                    'propellants': propellants,
                    'sas': self.vessel.control.sas,
                    'rcs': self.vessel.control.rcs,
                    'current_stage': self.vessel.control.current_stage,
                }

                self.telemetry_update.emit(telemetry)

                # Event detection
                cur_stage = self.vessel.control.current_stage
                if cur_stage != prev_stage_count:
                    self.event.emit('WARNING', f'Stage Separation — Stage {prev_stage_count} → {cur_stage}')
                    prev_stage_count = cur_stage

                if not max_q_announced and dyn_pressure > 35000:
                    self.event.emit('WARNING', f'Max-Q Region: {dyn_pressure:.0f} Pa')
                    max_q_announced = True

                time.sleep(0.05)  # ~20Hz

            except Exception as e:
                self.event.emit('CRITICAL', f'Telemetry Loop Error: {e}')
                time.sleep(1)

    def _process_commands(self):
        """Process all pending commands from the GUI."""
        while not self.command_queue.empty():
            try:
                cmd = self.command_queue.get_nowait()
                action = cmd.get('action')

                if action == 'set_throttle':
                    self.vessel.control.throttle = cmd['value']
                elif action == 'stage':
                    self.vessel.control.activate_next_stage()
                    self.event.emit('WARNING', 'Manual Staging Command Executed.')
                elif action == 'abort':
                    self.vessel.control.abort = True
                    self.event.emit('CRITICAL', 'ABORT COMMAND EXECUTED.')
                elif action == 'sas':
                    self.vessel.control.sas = not self.vessel.control.sas
                    state = 'ON' if self.vessel.control.sas else 'OFF'
                    self.event.emit('NOMINAL', f'SAS Toggled: {state}')
                elif action == 'rcs':
                    self.vessel.control.rcs = not self.vessel.control.rcs
                    state = 'ON' if self.vessel.control.rcs else 'OFF'
                    self.event.emit('NOMINAL', f'RCS Toggled: {state}')
            except queue.Empty:
                break

    def _run_demo_mode(self):
        """Emit zeroed telemetry for UI verification without kRPC."""
        self.event.emit('WARNING', 'Running in DEMO MODE — No kRPC connection.')
        while self._running:
            telemetry = {
                'altitude': 0, 'speed': 0, 'vertical_speed': 0, 'horizontal_speed': 0,
                'dynamic_pressure': 0, 'g_force': 1.0, 'pitch': 90.0, 'heading': 90.0,
                'roll': 0, 'throttle': 0, 'thrust': 0, 'twr': 0, 'mass': 0, 'met': 0,
                'apoapsis': 0, 'periapsis': 0, 'time_to_apoapsis': 0,
                'inclination': 0, 'eccentricity': 0, 'period': 0,
                'engines': [], 'propellants': {},
                'sas': False, 'rcs': False, 'current_stage': 0,
            }
            self.telemetry_update.emit(telemetry)
            time.sleep(0.05)

    def send_command(self, action, **kwargs):
        """Thread-safe command dispatch from GUI."""
        cmd = {'action': action}
        cmd.update(kwargs)
        self.command_queue.put(cmd)

    def stop(self):
        """Gracefully stop the thread."""
        self._running = False
        self.wait()
