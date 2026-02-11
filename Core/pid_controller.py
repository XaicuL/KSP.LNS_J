import time

class PIDController:
    """
    고성능 PID 제어기 (MIT 6.0002 개념 적용)
    비례(P), 적분(I), 미분(D) 항을 사용하여 로켓의 방향 및 엔진 출력을 정밀 제어합니다.
    """
    def __init__(self, kp, ki, kd, setpoint=0):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.setpoint = setpoint
        
        self.prev_error = 0
        self.integral = 0
        self.last_time = time.time()
        
    def update(self, current_value):
        now = time.time()
        dt = now - self.last_time
        if dt <= 0:
            dt = 1e-6
        
        error = self.setpoint - current_value
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt
        
        output = (self.kp * error) + (self.ki * self.integral) + (self.kd * derivative)
        
        self.prev_error = error
        self.last_time = now
        
        return output

    def reset(self):
        self.prev_error = 0
        self.integral = 0
        self.last_time = time.time()
