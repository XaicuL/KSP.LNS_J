"""Test a throttle command on a pre-launch, unlit vehicle; never stages."""
import time
import krpc


def main() -> int:
    connection = krpc.connect(name="Aerosim safe throttle test")
    try:
        vessel = connection.space_center.active_vessel
        if vessel.situation != connection.space_center.VesselSituation.pre_launch:
            raise RuntimeError("Vehicle must be in pre-launch state")
        if vessel.control.throttle != 0:
            raise RuntimeError("Initial throttle must be zero")
        if any(engine.active or engine.thrust > 0 for engine in vessel.parts.engines):
            raise RuntimeError("All engines must be inactive")
        try:
            vessel.control.throttle = 0.1
            time.sleep(0.5)
            observed = vessel.control.throttle
        finally:
            vessel.control.throttle = 0.0
        time.sleep(0.5)
        restored = vessel.control.throttle
        print(f"throttle={observed:.3f}; restored={restored:.3f}")
        if not (0.09 < observed < 0.11 and restored == 0):
            raise RuntimeError("Throttle readback did not match")
        return 0
    finally:
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
