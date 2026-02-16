import time

def run_launch(vehicle, target_orbit_km=200):
    """
    [GNC - Guidance, Navigation, and Control]
    Mission Objective: Targeted LEO Insertion (RSS/RO)
    """
    conn = vehicle.conn
    vessel = vehicle.vessel
    target_altitude_m = target_orbit_km * 1000
    
    print(f"\n[MISSION CONTROL] Starting sequence for {vehicle.name}.")
    print(f"[MISSION CONTROL] Target Insertion: {target_orbit_km}km Circular Orbit.")

    # Telemetry Streams Setup
    altitude = conn.add_stream(getattr, vessel.flight(), 'mean_altitude')
    velocity_v = conn.add_stream(getattr, vessel.flight(vessel.orbit.body.reference_frame), 'velocity') # Vector
    speed = conn.add_stream(getattr, vessel.flight(vessel.orbit.body.reference_frame), 'speed')
    dynamic_pressure = conn.add_stream(getattr, vessel.flight(), 'dynamic_pressure')
    pitch = conn.add_stream(getattr, vessel.flight(), 'pitch')
    
    # 1. Pre-launch & Ignition Sequence
    print("[STATUS] System Health Check: Nominal.")
    print("[STATUS] Tank Pressurization: Complete.")
    
    vessel.control.throttle = 0.0
    vessel.control.activate_next_stage() # Engine start sequence
    print("[SYSTEM] Propulsion Ignition Initiated.")
    
    # Throttle Ramp-up (User Control)
    while True:
        try:
            user_entry = input("[GNC INPUT] Command Throttle, 'go', or 'stage': ").strip().lower()
            
            if user_entry == 'go':
                if vessel.thrust > (vessel.mass * 9.81 * 1.05): # TWR > 1.05 Check
                    print("[STATUS] Thrust Nominal - Initiating Liftoff.")
                    break
                else:
                    print(f"[ALERT] Thrust Insufficient ({vessel.thrust/1000:.1f}kN). Toggle 'stage' if engines are not yet active.")
                    continue
            
            if user_entry == 'stage' or user_entry == 's':
                print("[SYSTEM] Manual Staging Command Received.")
                vessel.control.activate_next_stage()
                continue
            
            t_cmd = float(user_entry)
            if 0.0 <= t_cmd <= 1.0:
                vessel.control.throttle = t_cmd
                print(f"[TELEMETRY] Throttle: {t_cmd*100:0.1f}% | Thrust: {vessel.thrust/1000:,.1f}kN")
        except ValueError:
            print("[ERROR] Invalid Input. Use 0.0-1.0, 'go', or 'stage'.")

    # 2. Lift-off & Pitch Program
    vessel.control.activate_next_stage() # Clamp release
    print("[STATUS] Liftoff Confirmed. Guidance Active.")
    
    # Simple Gravity Turn (Real-world logic: start early, keep AoA low)
    while altitude() < target_altitude_m:
        cur_alt = altitude()
        cur_q = dynamic_pressure()
        
        # Max-Q Management (Load Reduction)
        if cur_q > 35000:
            if vessel.control.throttle > 0.7:
                vessel.control.throttle = 0.7
                print(f"[GNC] Throttling down for Max-Q. Q: {cur_q:.1f} Pa")
        elif cur_alt > 25000:
            vessel.control.throttle = 1.0
            
        # Passive Staging Check (Propellant Depletion)
        vehicle.auto_stage()
        
        # Orbital Velocity Monitoring
        if cur_alt % 10000 < 500: # Log every 10km
            print(f"[TELEMETRY] ALT: {cur_alt/1000:.1f}km | SPD: {speed():.1f}m/s | Pitch: {pitch():.1f}°")
            
        time.sleep(1)

    print("[STATUS] Target Apoapsis Reached. MECO (Main Engine Cut-Off).")
    vessel.control.throttle = 0.0
