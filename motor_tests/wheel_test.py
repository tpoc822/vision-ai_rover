from gpiozero import Motor
from time import sleep
pins = {'motor1': (19, 26), 'motor2': (20, 21), 'motor3': (22, 27), 'motor4': (24, 23)}
for name, (a, b) in pins.items():
    m = Motor(a, b)
    input(f'\n[{name} {a},{b}] 엔터 → 1초간 forward')
    m.forward(0.8); sleep(1); m.stop()
    m.close()
print('끝')
