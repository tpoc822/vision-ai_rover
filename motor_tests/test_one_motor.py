from motor_module import _motors
from time import sleep
a, b = _motors[0]   # motor1 하나만 (우측 뒷바퀴)
try:
    print('motor1 only, full duty, 3s')
    b.value = 0; a.value = 1.0
    sleep(3)
    a.value = 0
    print('done')
finally:
    a.value = 0; b.value = 0
