class BaseRocket:
    """
    모든 로켓의 부모 클래스. 제원 및 핵심 kRPC 연결 관리를 담당합니다.
    """
    def __init__(self, connection, name="Base Rocket"):
        self.conn = connection
        self.vessel = connection.space_center.active_vessel
        self.name = name
        
        # 기본 제원 (자식 클래스에서 오버라이드)
        self.max_thrust = 0
        self.engine_count = 0
        self.staging_ready = True

    def get_twr(self):
        """현재 추진력을 바탕으로 TWR(Thrust-to-Weight Ratio) 계산"""
        thrust = self.vessel.thrust
        mass = self.vessel.mass
        gravity = self.vessel.orbit.body.surface_gravity
        if mass * gravity == 0:
            return 0
        return thrust / (mass * gravity)

    def auto_stage(self):
        """연료 소진 시 자동으로 다음 스테이지로 넘어가는 로직"""
        # krPC 자원 확인 로직 추가 가능
        pass
