from .base_rocket import BaseRocket

class N1SJ(BaseRocket):
    """
    N1S-J 스타십(Starship) 모델 설정
    추력: 75000kN (Super Heavy 기준), 엔진: 33개
    RSS/RO 환경에서 수동 엔진 점화(Static Fire 시뮬레이션)가 가능하도록 설정되었습니다.
    """
    def __init__(self, connection):
        super().__init__(connection, name="N1S-J Starship")
        # 실제 Super Heavy의 거대한 추력 반영
        self.max_thrust = 75000000  # 75,000 kN
        self.engine_count = 33
