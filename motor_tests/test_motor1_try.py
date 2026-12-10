# file name: test_motor.py

from gpiozero import Motor
motor1 = Motor(26, 19)

print('Press Ctrl+C to stop')
print('-'*30)

try:
    while True:
        print('Motor 1 Forward', end='\r')
        motor1.forward()

except KeyboardInterrupt:
    print('Stopped. ctrl+c pressed.')
except Exception as err:
    print(f'Error : {err}')
finally:
    print('Motor stopped')
    motor1.stop()
