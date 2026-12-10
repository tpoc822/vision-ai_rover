# file name: motor_module.py
# AI-Rover 모터 제어 모듈

from gpiozero import Motor, Robot

# AI-Rover 모터 핀 번호 설정 (GPIO 핀 번호)
motor1 = Motor(20, 21)   # 우측 뒷바퀴
motor2 = Motor(20, 21)   # 좌측 앞바퀴
motor3 = Motor(22, 27)   # 우측 앞바퀴
motor4 = Motor(24, 23)   # 좌측 뒷바퀴

# AI-Rover 오른쪽 축, 왼쪽 축 설정
# ※ 실제 모터 배치 확인 결과: 우측 = motor1, motor3 / 좌측 = motor2, motor4
right_wheel = Robot(motor1, motor2)
left_wheel = Robot(motor3, motor4)

MIN_SPEED_RIGHT = 0.3             # right wheel 최소 속도 (0.0 ~ 1.0)
MIN_SPEED_LEFT = 0.3             # left wheel 최소 속도 (0.0 ~ 1.0)

def map_speed(logical_speed, min_speed):
    if logical_speed == 0.0:
        return 0.0
        
    # 0.0 ~ 1.0 사이로 값 제한 (오류 방지)
    if logical_speed > 1.0:
        logical_speed = 1.0
    elif logical_speed < 0.0:
        logical_speed = 0.0
        
    # 선형 매핑 공식 적용
    physical_speed = min_speed + (logical_speed * (1.0 - min_speed))
    
    return physical_speed

# AI-Rover forward
def move_forward(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_wheel.forward(speed=right_speed)
    left_wheel.forward(speed=left_speed)

# AI-Rover backward
def move_backward(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_wheel.backward(speed=right_speed)
    left_wheel.backward(speed=left_speed)

# AI-Rover curve left
def move_curve_left(current_speed):
    right_speed = map_speed(current_speed*1.0, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed*0.4, MIN_SPEED_LEFT)
    right_wheel.forward(speed=right_speed)
    left_wheel.forward(speed=left_speed)

# AI-Rover curve right
def move_curve_right(current_speed):
    right_speed = map_speed(current_speed*0.4, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed*1.0, MIN_SPEED_LEFT)
    right_wheel.forward(speed=right_speed)
    left_wheel.forward(speed=left_speed)

# AI-Rover turn left
def move_turn_left(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_wheel.forward(speed=right_speed)
    left_wheel.backward(speed=left_speed)

# AI-Rover turn right
def move_turn_right(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_wheel.backward(speed=right_speed)
    left_wheel.forward(speed=left_speed)

# AI-Rover stop
def move_stop():
    right_wheel.stop()
    left_wheel.stop()

# AI-Rover motor cleanup
def cleanup_motor():
    move_stop()
    print('AI-Rover motors cleaned up')