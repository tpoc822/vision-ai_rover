# file name: onnx_test.py
# description: onnxruntime 기반 커스텀 YOLO(best.onnx) 실시간 객체 탐지 테스트 (교재 p.206 대체)
#              SSH 환경이라 cv2.imshow 대신 웹 브라우저(포트 5001)로 탐지 화면을 확인

import time
import threading
import cv2
from flask import Flask, Response
from picamera2 import Picamera2
from libcamera import Transform
from onnx_detector import OnnxYOLO

MODEL_PATH = 'best.onnx'
CONF_THRES = 0.4          # 이 값보다 확신이 낮은 탐지는 무시

app = Flask(__name__)
latest_jpg = None
lock = threading.Lock()


def detect_loop():
    global latest_jpg
    print('=== ONNX 경량화 모델 실시간 추론 시작 ===')
    model = OnnxYOLO(MODEL_PATH, conf_thres=CONF_THRES)
    print('클래스 :', model.names)

    cam = Picamera2()
    config = cam.create_preview_configuration(
        main={'size': (320, 240), 'format': 'BGR888'},
        transform=Transform(hflip=1, vflip=1)    # 카메라를 뒤집어 장착했으므로 180도 회전
    )
    cam.configure(config)
    cam.start()

    prev = time.time()
    try:
        while True:
            frame = cam.capture_array()

            # ONNXRuntime 엔진을 통한 객체 탐지
            detections = model.detect(frame)

            now = time.time()
            fps = 1.0 / (now - prev)
            prev = now

            annotated = model.draw(frame.copy(), detections)
            cv2.putText(annotated, f'ONNX FPS: {fps:.1f}', (10, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            if detections:
                found = ', '.join(f'{n}({c:.2f})' for n, c, _ in detections)
                print(f'[{fps:4.1f} FPS] {found}')

            ok, buf = cv2.imencode('.jpg', annotated)
            if ok:
                with lock:
                    latest_jpg = buf.tobytes()
    finally:
        cam.stop()


def gen_frames():
    while True:
        with lock:
            jpg = latest_jpg
        if jpg is not None:
            yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpg + b'\r\n'
        time.sleep(0.05)


@app.route('/')
def index():
    return ('<html><body style="background:#2c3e50;text-align:center;color:white;font-family:sans-serif">'
            '<h2>AI-Rover ONNX View</h2><img src="/video" width="640" height="480"></body></html>')


@app.route('/video')
def video():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    threading.Thread(target=detect_loop, daemon=True).start()
    print('브라우저에서 http://[라즈베리파이 IP]:5001 접속')
    try:
        app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)
    except KeyboardInterrupt:
        print('Stopped. Ctrl+C pressed.')
