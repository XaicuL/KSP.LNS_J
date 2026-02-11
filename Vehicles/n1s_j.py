from .base_rocket import BaseRocket

class N1SJ(BaseRocket):
    """
    N1S-J 로켓 설정
    추력: 500kN, 엔진: 1개
    """
    def __init__(self, connection):
        super().__init__(connection, name="N1S-J")
        self.max_thrust = 500000  # 500 kN
        self.engine_count = 1
