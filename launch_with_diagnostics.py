#!/usr/bin/env python3
"""KSP 1 kRPC launch test, adapted from the successful local launch."""

from pathlib import Path
import subprocess
import time

import krpc

CRAFT_NAME = "Aerosim Control Test 65t"
COUNTDOWN = Path(__file__).with_name("countdown.aiff")


def main():
    connection = krpc.connect(name="Aerosim launch", address="127.0.0.1")
    space_center = connection.space_center
    vessel = space_center.active_vessel
    engines = [
        engine for engine in vessel.parts.engines
        if engine.part.title in ("LR79", "S-3D Vernier Exhaust")
    ]
    clamps = [part.launch_clamp for part in vessel.parts.all if part.launch_clamp]

    print(f"기체: {vessel.name}, 질량: {vessel.mass / 1000:.2f} t")
    print(f"엔진: {len(engines)}개, 발사대 고정 장치: {len(clamps)}개")
    if (
        vessel.name != CRAFT_NAME
        or vessel.situation != space_center.VesselSituation.pre_launch
        or len(engines) != 3
        or len(clamps) != 4
        or any(not engine.has_fuel or engine.active for engine in engines)
        or any(engine.active for engine in vessel.parts.engines)
    ):
        connection.close()
        raise SystemExit("발사 전 조건이 맞지 않아 중단했습니다. 엔진을 점화하지 않았습니다.")

    released = False
    try:
        print("화면을 봐 주세요. 카운트다운 시작!")
        subprocess.run(["afplay", str(COUNTDOWN)], check=True)
        if vessel.situation != space_center.VesselSituation.pre_launch:
            raise RuntimeError("카운트다운 중 기체 상태가 바뀌었습니다.")

        vessel.control.throttle = 1.0
        for engine in engines:
            engine.active = True
        print("점화: 주 엔진 추력을 확인합니다.")

        for _ in range(30):
            time.sleep(0.5)
            thrust = sum(engine.thrust for engine in engines)
            print(f"추력: {thrust / 1000:.1f} kN", flush=True)
            main_engine = next(engine for engine in engines if engine.part.title == "LR79")
            try:
                module = next(m for m in main_engine.part.modules if m.name == "ModuleEnginesRF")
                fields = module.fields
                if "failed" in fields.get("Status", "").lower():
                    print(f"주 엔진 점화 실패: {fields.get('Cause', fields['Status'])}")
                    print("게임에서 Revert Flight → Revert to Launch 후 다시 시도하세요.")
                    break
            except Exception:
                # The normal thrust check still handles unavailable module information.
                pass
            if thrust > vessel.mass * 9.82 * 1.05:
                for clamp in clamps:
                    clamp.release()
                released = True
                print("고정 장치 분리! 이륙합니다.")
                break

        if not released:
            print("추력이 부족해 발사를 중단합니다. 고정 장치는 유지합니다.")
            return

        flight = vessel.flight(vessel.orbit.body.reference_frame)
        for second in range(1, 21):
            time.sleep(1)
            print(
                f"{second:2d}초 | 고도 {flight.mean_altitude:.0f} m | "
                f"상승 속도 {flight.vertical_speed:.1f} m/s",
                flush=True,
            )
        print("초기 상승 관측 종료. 자세 제어와 단 분리는 자동화되어 있지 않습니다.")
    finally:
        if not released:
            try:
                vessel.control.throttle = 0.0
                for engine in engines:
                    try:
                        engine.active = False
                    except Exception as error:
                        print(f"엔진 종료 확인 필요: {error}")
            except Exception as error:
                print(f"게임 연결을 확인해 주세요: {error}")
        connection.close()


if __name__ == "__main__":
    main()
