# GestureMix Studio 🎚️✋
Mini consola de audio en tiempo real controlada por gestos (webcam) + dashboard web en vivo.
Proyecto pensado como showcase de habilidades en **desarrollo de software** e **ingeniería de sonido**.

## Demo (Video)
- YouTube: (pon aquí tu link cuando lo subas)
- Capturas/GIF: (opcional)

---

## ¿Qué hace?
- Captura audio en tiempo real (mic/line in) y lo reproduce con baja latencia.
- Controla el **GAIN** con la posición de tu mano (MediaPipe) en rango 0 dB → 12 dB.
- Muestra telemetría en un dashboard web:
  - Gain actual
  - RMS
  - Peak
- Control manual desde la web (slider) vía WebSocket.

---

## Stack
- **Python 3.10+**
- Audio: `sounddevice`
- Visión / gestos: `opencv-python`, `mediapipe`
- Backend web: `FastAPI`, `Uvicorn`, `WebSocket`
- UI: HTML simple (MVP)

---

## Arquitectura (alto nivel)
- `audio_engine.py`: motor de audio + medición RMS/Peak
- `vision_gestures.py`: captura de cámara + tracking de mano + suavizado (EMA)
- `server.py`: FastAPI + WebSocket (telemetría y control)
- `main.py`: orquestación del sistema
- `ui/index.html`: dashboard

---

## Requisitos
- Windows / macOS / Linux
- Webcam
- Micrófono o entrada de audio
- Python 3.10+

---

## Instalación
### 1) Crear y activar entorno virtual (Windows PowerShell)
```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
```

## Audio pre-cargado (opcional)
Si quieres escuchar una pista cargada desde un WAV mientras controlas el gain con la mano:

1. Usa un archivo WAV PCM (8/16/32-bit) con el mismo samplerate del motor (48000 Hz).
2. Define la ruta en la variable de entorno `GESTUREMIX_AUDIO`.

Ejemplo (PowerShell):
```powershell
$env:GESTUREMIX_AUDIO="C:\ruta\tu_pista.wav"
python main.py
```
