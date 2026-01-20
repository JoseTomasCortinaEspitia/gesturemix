import uvicorn
from audio_engine import AudioEngine
from vision_gestures import GestureController
from server import create_app

def main():
    audio = AudioEngine(samplerate=48000, blocksize=256, channels=1)
    audio.start()

    gestures = GestureController(on_gain=audio.set_gain, cam_index=0)
    gestures.start()

    app = create_app(audio)
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()
