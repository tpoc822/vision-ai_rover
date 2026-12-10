from motor_module import _drive, right_wheel, left_wheel, move_stop, cleanup_motor
from time import sleep
try:
    print('[1] right 2 motors, 3s')
    _drive(right_wheel, 1.0); sleep(3); move_stop(); sleep(2)

    print('[2] all 4, staggered start (right -> 0.2s -> left), 3s')
    _drive(right_wheel, 1.0)
    sleep(0.2)                      # 기동 전류를 시간차로 분산
    _drive(left_wheel, 1.0)
    sleep(3); move_stop()
    print('done')
finally:
    cleanup_motor()
