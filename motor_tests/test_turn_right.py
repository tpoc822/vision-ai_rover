from motor_module import move_turn_right, move_stop, cleanup_motor
from time import sleep
try:
    print('turn right only, 1.5s')
    move_turn_right(0.5)
    sleep(1.5)
    move_stop()
    print('done')
finally:
    cleanup_motor()
