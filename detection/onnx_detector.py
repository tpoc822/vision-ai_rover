# file name: onnx_detector.py
# description: ultralytics(torch) 없이 onnxruntime만으로 YOLO11 ONNX 모델을 실행하는 모듈
#              교재의 YOLO('best.onnx') 를 대체함

import ast
import cv2
import numpy as np
import onnxruntime as ort


class OnnxYOLO:
    def __init__(self, model_path='best.onnx', conf_thres=0.4, iou_thres=0.45):
        self.session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])
        self.input_name = self.session.get_inputs()[0].name
        _, _, self.in_h, self.in_w = self.session.get_inputs()[0].shape   # 1x3x320x320
        self.conf_thres = conf_thres
        self.iou_thres = iou_thres

        # 클래스 이름: ONNX 파일 안에 저장된 메타데이터에서 읽음
        meta = self.session.get_modelmeta().custom_metadata_map
        self.names = ast.literal_eval(meta['names']) if 'names' in meta else {}

    def _letterbox(self, img):
        # 비율을 유지한 채 320x320 정사각형에 맞추고 남는 부분은 회색(114)으로 채움
        h, w = img.shape[:2]
        r = min(self.in_w / w, self.in_h / h)
        nw, nh = int(round(w * r)), int(round(h * r))
        resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
        canvas = np.full((self.in_h, self.in_w, 3), 114, dtype=np.uint8)
        dx, dy = (self.in_w - nw) // 2, (self.in_h - nh) // 2
        canvas[dy:dy + nh, dx:dx + nw] = resized
        return canvas, r, dx, dy

    def detect(self, frame_bgr):
        """frame_bgr : OpenCV(BGR) 이미지
        반환값 : [(클래스이름, 신뢰도, (x1, y1, x2, y2)), ...]  (원본 프레임 좌표)"""
        img, r, dx, dy = self._letterbox(frame_bgr)
        x = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).transpose(2, 0, 1)[None].astype(np.float32) / 255.0

        out = self.session.run(None, {self.input_name: x})[0][0].T   # (2100, 4+클래스수)
        boxes, scores = out[:, :4], out[:, 4:]
        cls_ids = scores.argmax(1)
        confs = scores[np.arange(len(scores)), cls_ids]

        keep = confs > self.conf_thres
        if not keep.any():
            return []
        boxes, confs, cls_ids = boxes[keep], confs[keep], cls_ids[keep]

        # (cx, cy, w, h) -> 원본 프레임 좌표 (x1, y1, x2, y2)
        cx, cy, bw, bh = boxes.T
        x1 = (cx - bw / 2 - dx) / r
        y1 = (cy - bh / 2 - dy) / r
        x2 = (cx + bw / 2 - dx) / r
        y2 = (cy + bh / 2 - dy) / r
        H, W = frame_bgr.shape[:2]
        x1, x2 = np.clip(x1, 0, W), np.clip(x2, 0, W)
        y1, y2 = np.clip(y1, 0, H), np.clip(y2, 0, H)

        # 겹치는 박스 정리 (클래스별 NMS)
        results = []
        for c in np.unique(cls_ids):
            idx = np.where(cls_ids == c)[0]
            rects = [[float(x1[i]), float(y1[i]), float(x2[i] - x1[i]), float(y2[i] - y1[i])] for i in idx]
            picked = cv2.dnn.NMSBoxes(rects, confs[idx].tolist(), self.conf_thres, self.iou_thres)
            for p in np.array(picked).flatten():
                i = idx[p]
                results.append((self.names.get(int(c), str(c)), float(confs[i]),
                                (int(x1[i]), int(y1[i]), int(x2[i]), int(y2[i]))))
        return results

    @staticmethod
    def draw(frame, detections):
        # 탐지 결과를 프레임 위에 박스와 이름으로 그림
        for name, conf, (x1, y1, x2, y2) in detections:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f'{name} {conf:.2f}', (x1, max(12, y1 - 4)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        return frame
