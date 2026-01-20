import asyncio
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
from pathlib import Path
import json

def create_app(audio_engine):
    app = FastAPI()

    ui_path = Path(__file__).parent / "ui" / "index.html"

    @app.get("/")
    def home():
        return HTMLResponse(ui_path.read_text(encoding="utf-8"))

    @app.websocket("/ws")
    async def ws(websocket: WebSocket):
        await websocket.accept()

        async def sender():
            while True:
                tel = audio_engine.get_telemetry()
                await websocket.send_text(json.dumps({"type": "telemetry", "data": tel}))
                await asyncio.sleep(0.05)  # 20 fps UI

        send_task = asyncio.create_task(sender())

        try:
            while True:
                msg = await websocket.receive_text()
                payload = json.loads(msg)
                if payload.get("type") == "set_gain":
                    audio_engine.set_gain(float(payload["value"]))
        except Exception:
            pass
        finally:
            send_task.cancel()

    return app
