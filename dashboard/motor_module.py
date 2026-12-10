# file name: motor_module.py
# AI-Rover 모터 제어 모듈

import os
from gpiozero import Motor, Robot

# AI-Rover 모터 핀 번호 설정 (GPIO 핀 번호) - 단독 테스트로 4개 모두 전진 확인
motor1 = Motor(26, 19)   # 우측 뒷바퀴
motor2 = Motor(20, 21)   # 우측 앞바퀴
motor3 = Motor(22, 27)   # 좌측 앞바퀴
motor4 = Motor(24, 23)   # 좌측 뒷바퀴

# AI-Rover 오른쪽 축, 왼쪽 축 설정
right_motors = Robot(motor1, motor2)
left_motors = Robot(motor3, motor4)

MIN_SPEED_RIGHT = 0.3             # right wheel 최소 속도 (0.0 ~ 1.0)
MIN_SPEED_LEFT = 0.42            # left wheel 최소 속도 (0.0 ~ 1.0)

def map_speed(logical_speed, min_speed):
    if logical_speed == 0.0:
        return 0.0
    if logical_speed > 1.0:
        logical_speed = 1.0
    elif logical_speed < 0.0:
        logical_speed = 0.0
    physical_speed = min_speed + (logical_speed * (1.0 - min_speed))
    return physical_speed

# AI-Rover forward
def move_forward(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover backward
def move_backward(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.backward(speed=right_speed)
    left_motors.backward(speed=left_speed)

# AI-Rover curve left
def move_curve_left(current_speed):
    # 바깥쪽(오른쪽) 1.5배 부스트, 안쪽(왼쪽)은 정지 문턱(0.4) 바로 위까지 감속
    right_speed = map_speed(current_speed*1.5, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed*0.1, MIN_SPEED_LEFT) * 0.95
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover curve right
def move_curve_right(current_speed):
    # 바깥쪽(왼쪽) 1.5배 부스트, 안쪽(오른쪽)은 정지 문턱(0.25) 바로 위까지 감속
    right_speed = map_speed(current_speed*0.1, MIN_SPEED_RIGHT) * 0.8
    left_speed = map_speed(current_speed*1.5, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover turn left
def move_turn_left(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.forward(speed=right_speed)
    left_motors.backward(speed=left_speed)

# AI-Rover turn right
def move_turn_right(current_speed):
    right_speed = map_speed(current_speed, MIN_SPEED_RIGHT)
    left_speed = map_speed(current_speed, MIN_SPEED_LEFT)
    right_motors.backward(speed=right_speed)
    left_motors.forward(speed=left_speed)

# AI-Rover stop
def move_stop():
    right_motors.stop()
    left_motors.stop()

# AI-Rover motor cleanup (종료 후 핀 floating으로 인한 모터 폭주 방지 포함)
def cleanup_motor():
    move_stop()
    for m in (motor1, motor2, motor3, motor4):
        m.close()
    os.system('pinctrl set 26,19,20,21,22,27,24,23 op dl')
    print('AI-Rover motors cleaned up')
