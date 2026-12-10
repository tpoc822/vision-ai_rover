# file name: test_motor.py

from gpiozero import Motor

motor3 = Motor(24, 23)

print('Press Ctrl+C to stop')
print('-'*30)

try:
    while True:
        print('Motor 2 Forward', end='\r')
        motor3.forward()

except KeyboardInterrupt:
    print('Stopped. ctrl+c pressed.')
except Exception as err:
    print(f'Error : {err}')
finally:
    print('Motor stopped')

    motor3.stop()

    # 종료 후 핀이 input으로 풀려 모터가 폭주하는 것 방지
    for m in (motor3):
        m.close()
    import os
    os.system('pinctrl set 26,19,20,21,22,27,24,23 op dl')
