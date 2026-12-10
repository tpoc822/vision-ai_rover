# AI-Rover : 라즈베리파이 자율주행 로버

Raspberry Pi 5 기반 4WD 로버. 웹 대시보드로 조종하면서 직접 학습한 YOLO11 모델로 물체를 실시간 인식한다.
교재 「피지컬AI 컴퓨팅 – 모빌리티 자율동작편」 실습을 바탕으로, 실제 하드웨어에서 생긴 문제를 직접 해결하며 수정한 코드다.

## 하드웨어
- Raspberry Pi 5, 4WD DC 모터 + TB6612 모터 드라이버 2개
- Pi Camera (ov5647), 18650 배터리 2개

## 폴더 구조
| 폴더 | 내용 |
|---|---|
| `dashboard/` | 최종 Flask 웹 대시보드: Q/W/E/A/S/D 조종, 녹화, 프레임 추출, 물체 인식 ON/OFF |
| `detection/` | onnxruntime 실시간 탐지 테스트 (웹 포트 5001) |
| `models/` | 커스텀 학습 모델 `best.onnx` (YOLO11n, imgsz 320, 8 클래스) |
| `motor_tests/` | GPIO 신호 테스트, 바퀴 단독 테스트, 최소 구동 속도 측정 등 진단 코드 |
| `legacy/` | 초기 버전 웹 조종 코드 (소프트 스타트 적용 모터 모듈) |
| `scripts/` | 모터 핀 LOW 고정 스크립트, 부팅 설정 |

## 실행
```bash
source ~/ai_rover/ai_rover_venv/bin/activate
pip install flask opencv-python onnxruntime   # picamera2는 OS 패키지
cp models/best.onnx dashboard/
cd dashboard && python3 flask_web_control.py
# 브라우저: http://<라즈베리파이 IP>:5000
```

## 주요 해결 내용
- **기동 전류 래치**: 4개 모터 동시 출발 시 배터리 보호회로 차단 → 소프트 스타트·시차 기동
- **회전 불가**: Robot 좌/우 그룹이 대각선으로 묶여 있던 문제 → 실제 배치에 맞게 핀 재배치
- **모터 폭주**: 부팅·종료 시 GPIO가 floating → `config.txt`에 `gpio=...=op,dl`, 종료 시 `pinctrl`로 LOW 고정
- **PyTorch 없는 추론**: Colab에서 학습·ONNX 변환 후, 파이는 onnxruntime만으로 추론하는 `onnx_detector.py` 직접 구현

## 모델 성능 (Valid)
mAP50 0.900 · mAP50-95 0.650 · Precision 0.757 · Recall 0.827
클래스: bag, blue_bag, bottle, box, cup, remote, rover, shoe
