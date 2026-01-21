import numpy as np
import sounddevice as sd
import threading
import time
import wave

class AudioEngine:
    def __init__(self, samplerate=48000, blocksize=256, channels=1, audio_file=None):
        self.samplerate = samplerate
        self.blocksize = blocksize
        self.channels = channels

        self.gain_db = 0.0  # controlado por gesto/UI
        self.gain_linear = 1.0
        self.rms = 0.0
        self.peak = 0.0

        self._lock = threading.Lock()
        self._running = False
        self._stream = None
        self._last_report = time.time()

        self._audio_data = None
        self._audio_pos = 0
        if audio_file:
            self._load_audio_file(audio_file)

    def _load_audio_file(self, path):
        with wave.open(path, "rb") as wf:
            file_rate = wf.getframerate()
            file_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            frame_count = wf.getnframes()
            raw = wf.readframes(frame_count)

        if file_rate != self.samplerate:
            raise ValueError(
                f"Sample rate del archivo ({file_rate}) no coincide con {self.samplerate}"
            )

        dtype = None
        if sampwidth == 1:
            dtype = np.uint8
        elif sampwidth == 2:
            dtype = np.int16
        elif sampwidth == 4:
            dtype = np.int32
        else:
            raise ValueError("Formato WAV no soportado (solo 8/16/32-bit PCM).")

        audio = np.frombuffer(raw, dtype=dtype)
        if sampwidth == 1:
            audio = (audio.astype(np.float32) - 128.0) / 128.0
        else:
            max_val = float(np.iinfo(dtype).max)
            audio = audio.astype(np.float32) / max_val

        audio = audio.reshape(-1, file_channels)
        self._audio_data = audio
        self._audio_pos = 0
        self.channels = file_channels

    def set_gain(self, value: float):
        with self._lock:
            self.gain_db = float(np.clip(value, 0.0, 12.0))
            self.gain_linear = float(10 ** (self.gain_db / 20.0))

    def get_telemetry(self):
        with self._lock:
            return {
                "gain_db": self.gain_db,
                "gain_linear": self.gain_linear,
                "rms": self.rms,
                "peak": self.peak,
                "samplerate": self.samplerate,
                "blocksize": self.blocksize
            }

    def _callback(self, indata, outdata, frames, time_info, status):
        with self._lock:
            g = self.gain_linear

        if self._audio_data is not None:
            end_pos = self._audio_pos + frames
            if end_pos <= len(self._audio_data):
                src = self._audio_data[self._audio_pos:end_pos]
                self._audio_pos = end_pos % len(self._audio_data)
            else:
                first = self._audio_data[self._audio_pos:]
                remaining = end_pos - len(self._audio_data)
                second = self._audio_data[:remaining]
                src = np.vstack((first, second))
                self._audio_pos = remaining
        else:
            src = indata.astype(np.float32)

        y = src * g

        # Medición ligera (apta para callback)
        rms = float(np.sqrt(np.mean(y*y) + 1e-12))
        peak = float(np.max(np.abs(y)) + 1e-12)

        with self._lock:
            self.rms = rms
            self.peak = peak

        outdata[:, :y.shape[1]] = y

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
