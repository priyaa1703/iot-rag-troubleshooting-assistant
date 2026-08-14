import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC = "priya-iot-rag/motor01/current"
DEVICE_ID = "motor_01"

client = mqtt.Client()
client.connect(BROKER, PORT, keepalive=60)
client.loop_start()

print(f"Publishing simulated current readings to {BROKER}:{PORT} on '{TOPIC}'")
print("Ctrl+C to stop.\n")

reading_count = 0
in_spike = False
spike_remaining = 0

try:
    while True:
        reading_count += 1

        if not in_spike and reading_count % random.randint(10, 20) == 0:
            in_spike = True
            spike_remaining = random.randint(3, 6)

        if in_spike:
            current = round(random.uniform(4.5, 6.0), 2)
            spike_remaining -= 1
            if spike_remaining <= 0:
                in_spike = False
        else:
            current = round(random.uniform(2.0, 2.5) + random.uniform(-0.1, 0.1), 2)

        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "current_amps": current,
            "device_id": DEVICE_ID,
        }

        client.publish(TOPIC, json.dumps(payload), qos=0)
        tag = " <-- SPIKE" if in_spike else ""
        print(f"published: {current}A{tag}")

        time.sleep(3)

except KeyboardInterrupt:
    print("\nStopping simulator.")
    client.loop_stop()
    client.disconnect()