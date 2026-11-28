import cv2
import mediapipe as mp
from pathlib import Path
import threading
import time

from config import CAMERA_INDEX
from config import CAMERA_WIDTH
from config import CAMERA_HEIGHT


class GestureDetector:

    def __init__(self):
        model_path = Path(__file__).with_name("hand_landmarker.task")
        if not model_path.is_file():
            raise FileNotFoundError(
                f"Model deteksi tangan tidak ditemukan: {model_path}"
            )

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.65,
            min_hand_presence_confidence=0.65,
            min_tracking_confidence=0.65,
        )
        self.hands = mp.tasks.vision.HandLandmarker.create_from_options(options)

        self.camera = cv2.VideoCapture(CAMERA_INDEX)

        self.camera.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            CAMERA_WIDTH
        )

        self.camera.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            CAMERA_HEIGHT
        )
        self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        if not self.camera.isOpened():
            self.hands.close()
            raise RuntimeError("Webcam tidak dapat dibuka!")

        self._stop_event = threading.Event()
        self._result_lock = threading.Lock()
        self._result = ("NO_HAND", (0.5, 0.5))
        self._frame = None
        self._error = None
        self._worker = threading.Thread(
            target=self._detect_loop,
            name="gesture-detector",
            daemon=True,
        )
        self._worker.start()

    # Membaca status jari
    def detect_fingers(self, landmarks):

        fingers = []

        finger_tips = [8, 12, 16, 20]
        finger_pips = [6, 10, 14, 18]

        for tip, pip in zip(finger_tips, finger_pips):
            if landmarks[tip].y < landmarks[pip].y:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    # Membaca gesture tangan
    def classify_gesture(self, landmarks):

        fingers = self.detect_fingers(landmarks)
        extended_fingers = sum(fingers)

        if fingers == [1, 0, 0, 0]:
            gesture = "ONE"
        elif extended_fingers >= 4:
            gesture = "OPEN_PALM"
        elif extended_fingers == 0:
            gesture = "FIST"
        else:
            gesture = "NEUTRAL"

        return gesture

    # Mengambil posisi tangan
    def get_hand_position(self, landmarks):
        palm = landmarks[9]
        x = palm.x
        y = palm.y

        return x, y

    def _detect_loop(self):
        timestamp_ms = 0

        try:
            while not self._stop_event.is_set():
                success, frame = self.camera.read()
                if not success:
                    time.sleep(0.01)
                    continue

                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb_frame,
                )
                timestamp_ms = max(
                    timestamp_ms + 1,
                    time.monotonic_ns() // 1_000_000,
                )
                results = self.hands.detect_for_video(image, timestamp_ms)

                if results.hand_landmarks:
                    landmarks = results.hand_landmarks[0]
                    result = (
                        self.classify_gesture(landmarks),
                        self.get_hand_position(landmarks),
                    )
                else:
                    result = ("NO_HAND", (0.5, 0.5))

                with self._result_lock:
                    self._result = result
                    self._frame = rgb_frame.copy()
        except Exception as error:
            with self._result_lock:
                self._error = error

    def update(self):
        with self._result_lock:
            if self._error is not None:
                raise RuntimeError("Deteksi gesture gagal.") from self._error
            return self._result

    def get_frame(self):
        with self._result_lock:
            if self._error is not None:
                raise RuntimeError("Deteksi gesture gagal.") from self._error
            return self._frame.copy() if self._frame is not None else None

    # Menutup webcam
    def close(self):
        self._stop_event.set()
        self._worker.join(timeout=3)
        if self._worker.is_alive():
            self.camera.release()
            self._worker.join(timeout=2)
        if self._worker.is_alive():
            raise RuntimeError("Thread deteksi gesture tidak berhenti.")
        self.camera.release()
        self.hands.close()