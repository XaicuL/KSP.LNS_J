import time

def run_launch(rocket, target_altitude=80000):
    """
    지정된 고도까지의 궤도 진입 임무 수행
    """
    vessel = rocket.vessel
    print(f"[{rocket.name}] 궤도 진입 임무를 시작합니다. 목표 고도: {target_altitude}m")
    
    # 카운트다운
    for i in range(3, 0, -1):
        print(f"T-minus {i}...")
        time.sleep(1)
    
    # 이륙
    print("이륙!")
    vessel.control.throttle = 1.0
    vessel.control.activate_next_stage()
    
    # 간단한 중력 턴 시뮬레이션 (실제로는 PID 필요)
    while vessel.flight().mean_altitude < target_altitude:
        # 고도에 따라 피치 조절 로직 추가 가능
        time.sleep(1)
        
    print("목표 고도 도달. 엔진 정지.")
    vessel.control.throttle = 0.0
