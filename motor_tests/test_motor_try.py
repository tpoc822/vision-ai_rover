# file name: test_motor.py

from gpiozero import Motor
from time import sleep

SPEED = 0.5   # 4개 동시 기동 시 돌입전류를 줄이기 위해 출력 제한 (0.0~1.0)

motor1 = Motor(26, 19)
motor2 = Motor(20, 21)
motor3 = Motor(22, 27)
motor4 = Motor(24, 23)

print('Press Ctrl+C to stop')
print('-'*30)

try:
    motor1.forward(SPEED)
    motor2.forward(SPEED)
    motor3.forward(SPEED)
    motor4.forward(SPEED)
    while True:
        print('Motor 1,2,3,4 Forward', end='\r')
        sleep(0.1)
except KeyboardInterrupt:
    print('Stopped. ctrl+c pressed.')
except Exception as err:
    print(f'Error : {err}')
finally:
    print('Motor stopped')
    motor1.stop()
    motor2.stop()
    motor3.stop()
    motor4.stop()
    # 종료 후 핀이 input으로 풀려 모터가 폭주하는 것 방지
    for m in (motor1, motor2, motor3, motor4):
        m.close()
    import os
    os.system('pinctrl set 26,19,20,21,22,27,24,23 op dl')