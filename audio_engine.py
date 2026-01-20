import numpy as np
import sounddevice as sd
import threading
import time

class AudioEngine:
    def __init__(self, samplerate=48000, blocksize=256, channels=1):
        self.samplerate = samplerate
        self.blocksize = blocksize
        self.channels = channels

        self.gain = 1.0  # controlado por gesto/UI
        self.rms = 0.0
        self.peak = 0.0

        self._lock = threading.Lock()
        self._running = False
        self._stream = None
        self._last_report = time.time()

    def set_gain(self, value: float):
        with self._lock:
            self.gain = float(np.clip(value, 0.0, 3.0))

    def get_telemetry(self):
        with self._lock:
            return {
                "gain": self.gain,
                "rms": self.rms,
                "peak": self.peak,
                "samplerate": self.samplerate,
                "blocksize": self.blocksize
            }

    def _callback(self, indata, outdata, frames, time_info, status):
        x = indata[:, 0].astype(np.float32)

        with self._lock:
            g = self.gain

        y = x * g

        # Medición ligera (apta para callback)
        rms = float(np.sqrt(np.mean(y*y) + 1e-12))
        peak = float(np.max(np.abs(y)) + 1e-12)

        with self._lock:
            self.rms = rms
            self.peak = peak

        outdata[:, 0] = y

    def start(self, input_device=None, output_device=None):
        self._running = True
        self._stream = sd.Stream(
            samplerate=self.samplerate,
            blocksize=self.blocksize,
            channels=self.channels,
            dtype="float32",
            callback=self._callback,
            device=(input_device, output_device)
        )
        self._stream.start()

    def stop(self):
        self._running = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
