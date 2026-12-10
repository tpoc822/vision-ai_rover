# file name: extract_frames.py
# 녹화한 동영상을 일정 간격(0.5초)으로 잘라 학습용 이미지(jpg)로 저장하는 프로그램

import os
import glob
import time
import cv2

VIDEO_DIR = 'videos'            # 녹화 영상이 저장된 폴더
SAVE_DIR = 'dataset_images'     # 추출한 이미지를 저장할 폴더
INTERVAL_SEC = 0.5              # 추출 간격(초)

os.makedirs(SAVE_DIR, exist_ok=True)

def extract_frames(video_path):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f'Error : cannot open {video_path}')
        return 0

    # 영상의 fps를 읽어 몇 프레임마다 1장씩 저장할지 계산
    fps = round(cap.get(cv2.CAP_PROP_FPS))
    if fps == 0:
        fps = 15
    frame_interval = max(1, int(fps * INTERVAL_SEC))

    name = os.path.splitext(os.path.basename(video_path))[0]
    count = 0          # 읽은 전체 프레임 수
    saved_count = 0    # 저장한 이미지 수

    while True:
        ret, frame = cap.read()
        if not ret:            # 영상 끝
            break

        if count % frame_interval == 0:
            filename = f'{name}_{saved_count:03d}.jpg'
            cv2.imwrite(os.path.join(SAVE_DIR, filename), frame)
            saved_count += 1

        count += 1

    cap.release()
    print(f'{name} : {count} frames -> {saved_count} images saved')
    return saved_count

def main():
    video_files = glob.glob(os.path.join(VIDEO_DIR, '*.mp4'))
    if not video_files:
        print('No video found. Record first.')
        return

    # 가장 최근에 녹화한 영상 선택
    latest_video = max(video_files, key=os.path.getctime)
    print(f'Target video : {latest_video}')

    start = time.time()
    extract_frames(latest_video)
    print(f'Done! ({time.time() - start:.1f} sec) -> {SAVE_DIR}/')

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Stopped. ctrl+c pressed.')
    except Exception as err:
        print(f'Error : {err}')
