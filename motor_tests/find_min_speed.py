# file name: find_min_speed.py
# 정지 없이 듀티를 연속 상승시켜 구동 시작 임계점 측정 (기동 1회)
from motor_module import _drive, right_wheel, left_wheel, move_stop, cleanup_motor
from time import sleep

def test(label, right_sign, left_sign):
    print(f'\n=== {label} ===')
    duty = 0.20
    while duty <= 1.01:
        print(f'duty {duty:.2f}', flush=True)
        _drive(right_wheel, right_sign * duty)
        _drive(left_wheel,  left_sign  * duty)
        sleep(1.5)                 # 정지하지 않고 바로 다음 듀티로
        duty = round(duty + 0.05, 2)
    move_stop()

try:
    test('FORWARD - 4바퀴 다 구르기 시작하는 duty 기록', +1, +1)
    input('\n임계점 메모 후 엔터 → 회전 테스트 (배터리 상태 안 좋으면 재삽입 후 엔터)')
    test('TURN RIGHT - 차체가 돌기 시작하는 duty 기록', -1, +1)
except KeyboardInterrupt:
    print('stopped')
finally:
    cleanup_motor()
