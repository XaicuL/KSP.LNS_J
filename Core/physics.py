import math

# 주요 상수
G = 6.67430e-11  # 중력 상수
KERBIN_RADIUS = 600000  # Kerbin 반경 (m)
KERBIN_GM = 3.5316000e12  # Kerbin의 GM (μ)

def calculate_orbital_speed(altitude, body_gm=KERBIN_GM, body_radius=KERBIN_RADIUS):
    """지정된 고도에서의 원형 궤도 속도 계산"""
    r = body_radius + altitude
    return math.sqrt(body_gm / r)

def calculate_atmospheric_density(altitude):
    """Kerbin 대기 밀도 근사치 (고도에 따른 감쇠)"""
    # 단순화된 스케일 하이트 모델
    scale_height = 5600
    if altitude > 70000:
        return 0
    return math.exp(-altitude / scale_height)
