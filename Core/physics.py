import math

# RSS (Real Solar System) 기반 주요 상수
G = 6.67430e-11  # 중력 상수
EARTH_RADIUS = 6371000  # 지구 반경 (m)
EARTH_GM = 3.986004418e14  # 지구의 GM (μ)
MOON_RADIUS = 1737100  # 달 반경 (m)
MOON_GM = 4.902800066e12  # 달의 GM (μ)

def calculate_orbital_speed(altitude, body_gm=EARTH_GM, body_radius=EARTH_RADIUS):
    """지정된 고도에서의 원형 궤도 속도 계산 (RSS 기준)"""
    r = body_radius + altitude
    return math.sqrt(body_gm / r)

def calculate_atmospheric_density(altitude):
    """지구 대기 밀도 근사치 (FAR 모드 사용 시 kRPC에서 직접 읽는 것이 정확함)"""
    # 단순화된 스케일 하이트 모델은 RSS/FAR 환경에서 부정확할 수 있으므로 
    # 실제 비행 시에는 vessel.flight().atmosphere_density를 사용하는 것을 권장합니다.
    scale_height = 8500  # 지구 대기 스케일 하이트 약 8.5km
    if altitude > 140000: # RSS 대기권 경계는 Kerbin보다 훨씬 높음
        return 0
    return math.exp(-altitude / scale_height)
