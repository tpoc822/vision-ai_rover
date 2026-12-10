# file name: motor_module.py
# AI-Rover 모터 제어 모듈

from gpiozero import Motor, Robot

# AI-Rover 모터 핀 번호 설정 (GPIO 핀 번호)
motor1 = Motor(26, 19)   # 우측 뒷바퀴
motor2 = Motor(22, 27)   # 우측 앞바퀴
motor3 = Motor(20, 21)   # 좌측 앞바퀴
motor4 = Motor(24, 23)   # 좌측 뒷바퀴

# AI-Rover 오른쪽 축, 왼쪽 축 설정
right_motors = Robot(motor1, motor2)
left_motors = Robot(motor3, motor4)

# AI-Rover 최소 속도 설정 (0.0 ~ 1.0)
MIN_SPEED_RIGHT = 0.28
MIN_SPEED_LEFT = 0.32

# AI-Rover 속도 선형 매핑 함수
def map_speed(target_speed, min_speed):
    # 1. 정지 명령일 경우 즉시 정지
    if target_speed == 0.0:
        return 0.0
        
    # 2. 0.0 ~ 1.0 사이로 값 제한 (Clamping - 오류 방지)
    if target_speed > 1.0:
        target_speed = 1.0
    elif target_speed < 0.0:
        target_speed = 0.0
        
    # 3. 선형 매핑 공식 적용 (오타 수정 부분)
    # 실제 물리 속도 = 최소 구동 속도 + (목표 속도 * 가용 속도 구간)
    physical_speed = min_speed + (target_speed * (1.0 - min_speed))
    
    return physical_speed

# AI-Rover forward
def move_forward(target_speed):
    right_speed = map_speed(target_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(target_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover backward
def move_backward(target_speed):
    right_speed = map_speed(target_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(target_speed, MIN_SPEED_LEFT)
    right_motors.backward(speed=right_speed)
    left_motors.backward(speed=left_speed)

# AI-Rover curve left
def move_curve_left(target_speed):
    right_speed = map_speed(target_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(target_speed*0.5, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover curve right
def move_curve_right(target_speed):
    right_speed = map_speed(target_speed*0.5, MIN_SPEED_RIGHT)
    left_speed = map_speed(target_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover turn left
def move_turn_left(target_speed):
    right_speed = map_speed(target_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(target_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.backward(speed=left_speed)

# AI-Rover turn right
def move_turn_right(target_speed):
    right_speed = map_speed(target_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(target_speed, MIN_SPEED_LEFT)
    right_motors.backward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover stop
def move_stop():
    right_motors.stop()
    left_motors.stop()

# AI-Rover motor cleanup
def cleanup_motor():
    move_stop()
    print('AI-Rover motors cleaned up')