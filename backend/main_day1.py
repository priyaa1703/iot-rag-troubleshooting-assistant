import json
import threading
from datetime import datetime

import paho.mqtt.client as mqtt
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db import init_db, save_reading, get_recent_readings

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "priya-iot-rag/motor01/current"  # must match simulator's topic exactly

app = FastAPI(title="IoT RAG Assistant - Day 1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def on_connect(client, userdata, flags, rc):
    print(f"[MQTT] connected (rc={rc}), subscribing to '{TOPIC}'")
    client.subscribe(TOPIC)


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        ts = datetime.fromisoformat(payload["timestamp"])
        save_reading(
            device_id=payload["device_id"],
            current_amps=payload["current_amps"],
            timestamp=ts,
        )
        print(f"[MQTT] saved reading: {payload['current_amps']}A")
    except Exception as e:
        print(f"[MQTT] failed to process message: {e}")


def start_mqtt_thread():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_forever()


@app.on_event("startup")
def startup():
    init_db()
    thread = threading.Thread(target=start_mqtt_thread, daemon=True)
    thread.start()


@app.get("/")
def root():
    return {"status": "running", "day": 1}


@app.get("/readings/recent")
def recent_readings(minutes: int = 30):
    return get_recent_readings(minutes=minutes)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main_day1:app", host="0.0.0.0", port=8000, reload=False)
    