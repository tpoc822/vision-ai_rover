# file name: flask_web_control.py
# Flask 기반 웹 브라우저에서 AI-Rover를 제어하는 프로그램

# libraries
import os
import time
import cv2
import threading
from flask import Flask, render_template, Response
from picamera2 import Picamera2
from libcamera import Transform

# 완성한 모터 제어 모듈 불러오기
import motor_module as rover
from onnx_detector import OnnxYOLO

# 물체 인식 (onnxruntime)
detector = OnnxYOLO('best.onnx', conf_thres=0.4)
detect_on = True          # 웹 버튼으로 켜고 끔
DETECT_EVERY = 2          # 2프레임마다 1번 추론 (나머지는 직전 결과 재사용 -> 영상 끊김 감소)
last_dets = []
frame_count = 0

app = Flask(__name__)

# 데이터 수집용 이미지 저장 폴더 생성
SAVE_DIR = 'dataset_images'
os.makedirs(SAVE_DIR, exist_ok=True)

# 전역변수 선언 : 카메라 객체 및 현재 프레임
cam = Picamera2()
current_frame = None

# 영상 녹화용 전역변수
VIDEO_DIR = 'videos'
os.makedirs(VIDEO_DIR, exist_ok=True)
VIDEO_FPS = 15                 # 저장 영상 fps (재생 속도가 빠르거나 느리면 조정)
video_writer = None
rec_lock = threading.Lock()

# 카메라 실시간 스트리밍을 위한 제너레이터 함수
def gen_frames():
    global current_frame
    while True:
        # 1. 카메라에서 프레임 읽기
        frame = cam.capture_array()
        
        # 2. 사진 촬영 버튼을 눌렀을 때 저장할 수 있도록 현재 프레임을 복사해둠
        current_frame = frame.copy()

        # 녹화 중이면 현재 프레임을 영상 파일에 기록
        with rec_lock:
            if video_writer is not None:
                video_writer.write(frame)
        
        # 3. 영상을 웹으로 전송하기 위해 JPEG 형식으로 인코딩
        global last_dets, frame_count
        show = frame
        if detect_on:
            if frame_count % DETECT_EVERY == 0:
                last_dets = detector.detect(frame)
            frame_count += 1
            show = detector.draw(frame.copy(), last_dets)
        ret, buffer = cv2.imencode('.jpg', show)
        frame_bytes = buffer.tobytes()
        
        # 4. 플라스크 스트리밍 형식으로 변환하여 계속 전송
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# ----------------- 웹 라우팅 (API) 설정 -----------------

@app.route('/')
def index():
    # 처음 접속했을 때 index.html 페이지를 보여줌
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    # HTML 페이지의 <img> 태그에 실시간 영상(gen_frames)을 쏘아줌
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/action/<cmd>')
def action(cmd):
    # 웹페이지에서 방향 버튼을 눌렀을 때 모터 제어 명령 처리
    speed = 0.3  # 기본 속도 (안전을 위해 70%로 설정)
    
    if cmd == 'forward':
        rover.move_forward(speed)
    elif cmd == 'backward':
        rover.move_backward(speed)
    elif cmd == 'left':
        rover.move_turn_left(speed)
    elif cmd == 'right':
        rover.move_turn_right(speed)
    elif cmd == 'curve_left':
        rover.move_curve_left(speed)     # Q: 전진하며 좌회전 (좌우 속도 차이)
    elif cmd == 'curve_right':
        rover.move_curve_right(speed)    # E: 전진하며 우회전 (좌우 속도 차이)
    elif cmd == 'stop':
        rover.move_stop()
        
    # 웹페이지 새로고침 없이 백그라운드 명령을 처리하기 위해 간단한 응답 반환
    return 'OK'

@app.route('/record/<cmd>')
def record(cmd):
    # 웹페이지의 녹화 버튼: 시작/중지
    global video_writer
    with rec_lock:
        if cmd == 'start' and video_writer is None:
            timestamp = time.strftime('%Y%m%d_%H%M%S')
            filepath = os.path.join(VIDEO_DIR, f'video_{timestamp}.mp4')
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(filepath, fourcc, VIDEO_FPS, (320, 240))
            print(f'Recording started: {filepath}')
            return 'recording'
        if cmd == 'stop' and video_writer is not None:
            video_writer.release()
            video_writer = None
            print('Recording stopped')
            return 'stopped'
    return 'ignored'

@app.route('/detect/<cmd>')
def detect_toggle(cmd):
    global detect_on, last_dets
    detect_on = (cmd == 'on')
    last_dets = []
    return 'on' if detect_on else 'off'

@app.route('/capture')
def capture():
    # 웹페이지에서 캡처 버튼을 눌렀을 때 사진을 폴더에 저장
    global current_frame
    if current_frame is not None:
        # 시간 정보(타임스탬프)를 이용하여 파일 이름 생성
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        filename = f'img_{timestamp}.jpg'
        filepath = os.path.join(SAVE_DIR, filename)
        
        # 이미지 저장
        cv2.imwrite(filepath, current_frame)
        return f'Success! {filename} saved successfully'
    
    return 'Error: Camera frame is not available.'

# ----------------- 메인 실행 및 안전 코드 -----------------

def main():
    print('Initializing the camera...')
    
    # Vision 연산 및 원활한 웹 스트리밍을 위해 카메라 해상도를 낮춤 (320x240)
    config = cam.create_preview_configuration(
        main={'size': (320, 240), 'format': 'BGR888'},
        transform=Transform(hflip=1, vflip=1)   # 카메라를 뒤집어 장착했으므로 180도 회전
    )
    cam.configure(config)
    cam.start()
    
    print('-' * 40)
    print('AI-Rover web server has started!')
    print('Access the web browser on your smartphone with the following address:')
    print('http://[Raspberry Pi IP address]:5000')
    print('To stop the server, press Ctrl+C in the terminal.')
    print('-' * 40)
    
    try:
        # 웹서버 실행 (host='0.0.0.0'은 외부 스마트폰이나 PC의 접속을 허용한다는 의미)
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print('\nStopped. Ctrl+C pressed.') 
        
    finally:
        # 프로그램 종료 시 안전하게 하드웨어 자원 반환
        with rec_lock:
            if video_writer is not None:
                video_writer.release()
        rover.cleanup_motor()
        cam.stop()
        print('Hardware resources safely released.')

if __name__ == '__main__':
    main()