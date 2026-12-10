# file name: test_motor.py

from gpiozero import Motor

motor3 = Motor(20, 21)

print('Press Ctrl+C to stop')
print('-'*30)

try:
    while True:
        print('Motor 3 Forward', end='\r')
        motor3.forward()

except KeyboardInterrupt:
    print('Stopped. ctrl+c pressed.')
except Exception as err:
    print(f'Error : {err}')
finally:
    print('Motor stopped')
    motor3.stop()
