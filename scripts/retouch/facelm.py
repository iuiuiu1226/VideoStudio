"""Face landmarks for small or large faces: full-range detector -> crop -> FaceLandmarker."""
import cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

class FaceLM:
    def __init__(self, model_dir, det_conf=0.5):
        self.det = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
            base_options=BaseOptions(model_asset_path=f"{model_dir}/blaze_face_full_range.tflite"),
            min_detection_confidence=det_conf))
        self.lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=f"{model_dir}/face_landmarker.task"), num_faces=1,
            min_face_detection_confidence=0.3, min_face_presence_confidence=0.3))

    def __call__(self, rgb):
        H, W = rgb.shape[:2]
        out = []
        for d in self.det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))).detections:
            b = d.bounding_box
            cx, cy, s = b.origin_x + b.width / 2, b.origin_y + b.height / 2, max(b.width, b.height) * 2.2
            x0, y0 = int(cx - s / 2), int(cy - s / 2); n = int(s)
            crop = np.zeros((n, n, 3), np.uint8)
            sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x0 + n), min(H, y0 + n)
            crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = rgb[sy0:sy1, sx0:sx1]
            R = 512; small = cv2.resize(crop, (R, R), interpolation=cv2.INTER_AREA if n > R else cv2.INTER_CUBIC)
            r = self.lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=small))
            if not r.face_landmarks: continue
            pts = np.array([[p.x * n + x0, p.y * n + y0] for p in r.face_landmarks[0]], np.float32)
            out.append({"score": d.categories[0].score, "pts": pts})
        return out
