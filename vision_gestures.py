import cv2
import mediapipe as mp
import numpy as np
import threading
import time

class GestureController:
    """
    Controla gain con la posición X de la muñeca (landmark 0).
    Izquierda = bajo gain, derecha = alto gain.
    """
    def __init__(self, on_gain, cam_index=0):
        self.on_gain = on_gain
        self.cam_index = cam_index

        self._running = False
        self._thread = None

        self._ema = 1.0
        self._alpha = 0.2  # suavizado

        self._mp_hands = mp.solutions.hands
        self._hands = self._mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6,
        )

    def _loop(self):
        cap = cv2.VideoCapture(self.cam_index)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)

        while self._running:
            ok, frame = cap.read()
            if not ok:
                time.sleep(0.01)
                continue

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = self._hands.process(rgb)

            if res.multi_hand_landmarks:
                lm = res.multi_hand_landmarks[0].landmark
                wrist_x = float(lm[0].x)  # 0..1

                target_gain = np.interp(wrist_x, [0.0, 1.0], [0.0, 2.2])
                self._ema = (1 - self._alpha) * self._ema + self._alpha * target_gain
                self.on_gain(float(self._ema))

                cv2.putText(frame, f"GAIN: {self._ema:.2f}", (20, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("GestureMix - Hand Control", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
