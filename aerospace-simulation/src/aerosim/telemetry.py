"""Read-only kRPC sample recorder; never changes vehicle controls."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import time

import krpc


def collect(conn, seconds: float, interval: float, output: Path) -> int:
    if seconds <= 0 or interval <= 0:
        raise ValueError("seconds and interval must be positive")
    output.mkdir(parents=True, exist_ok=False)
    vessel = conn.space_center.active_vessel
    body = vessel.orbit.body
    frame = body.reference_frame
    flight = vessel.flight(frame)
    metadata = {"vessel": vessel.name, "body": body.name, "frame": "celestial body reference_frame (body-fixed)", "units": {"ut_s": "s", "position_m": "m", "velocity_m_s": "m/s", "altitude_m": "m", "mass_kg": "kg"}, "start_utc": datetime.now(timezone.utc).isoformat(), "requested_duration_s": seconds, "interval_s": interval, "ksp_version": "not recorded", "mod_versions": "not recorded", "model_version": "none"}
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    start = time.monotonic()
    count = 0
    columns = ["wall_utc", "ut_s", "position_x_m", "position_y_m", "position_z_m", "velocity_x_m_s", "velocity_y_m_s", "velocity_z_m_s", "altitude_m", "mass_kg", "sample_duration_s"]
    with (output / "telemetry.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        while time.monotonic() - start < seconds:
            before = time.monotonic()
            ut = conn.space_center.ut
            position = vessel.position(frame)
            velocity = vessel.velocity(frame)
            altitude = flight.mean_altitude
            mass = vessel.mass
            writer.writerow([datetime.now(timezone.utc).isoformat(), ut, *position, *velocity, altitude, mass, time.monotonic() - before])
            f.flush()
            count += 1
            time.sleep(max(0.0, interval - (time.monotonic() - before)))
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--rpc-port", type=int, default=50000)
    parser.add_argument("--stream-port", type=int, default=50001)
    parser.add_argument("--seconds", type=float, default=10)
    parser.add_argument("--interval", type=float, default=0.5)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    conn = None
    try:
        conn = krpc.connect(name="Aerosim read-only telemetry", address=args.host, rpc_port=args.rpc_port, stream_port=args.stream_port)
        logging.info("Connected to kRPC at %s:%s", args.host, args.rpc_port)
        count = collect(conn, args.seconds, args.interval, args.output)
        logging.info("Recorded %s samples to %s", count, args.output)
        return 0
    except (Exception, KeyboardInterrupt) as exc:
        logging.error("Recording stopped: %s: %s", type(exc).__name__, exc)
        return 1
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
