from .base_rocket import BaseRocket

class N2SJ(BaseRocket):
    """
    N2S-J 로켓 설정
    추력: 2000kN, 엔진: 9개
    """
    def __init__(self, connection):
        super().__init__(connection, name="N2S-J")
        self.max_thrust = 2000000  # 2000 kN
        self.engine_count = 9
