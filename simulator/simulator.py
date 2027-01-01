import json, math, os, random, time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt


def make_client(device_id):
    """Окреме з'єднання на вузол, щоб кожен мав свій Last Will."""
    status = f"lab/v1/{device_id}/status"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=device_id)
    client.username_pw_set(os.environ["MQTT_USER"], os.environ["MQTT_PASSWORD"])
    # брокер сам опублікує offline, якщо зв'язок обірветься
    client.will_set(status, "offline", qos=1, retain=True)

    def on_connect(c, userdata, flags, reason_code, properties):
        print(device_id, "connect:", reason_code)
        if not reason_code.is_failure:
            c.publish(status, "online", qos=1, retain=True)

    client.on_connect = on_connect
    client.connect_async(os.environ["MQTT_HOST"], 1883, keepalive=15)
    client.loop_start()  # мережа у фоні, з перепідключенням
    return client


def cooling(seq, anomaly_step):
    temp = 4 + 0.5 * math.sin(seq / 10) + random.uniform(-0.1, 0.1)
    return {"temperature_c": round(temp + 1.2 * anomaly_step, 2)}


def meter(seq, anomaly_step):
    voltage = 230 + random.uniform(-1.5, 1.5) - (30 if anomaly_step else 0)
    return {"voltage_v": round(voltage, 1), "current_a": round(random.uniform(3.8, 4.4), 2)}


NODES = {"cooling-01": cooling, "meter-01": meter}
clients = {name: make_client(name) for name in NODES}

seq = 0
while True:
    time.sleep(5)
    seq += 1
    phase = seq % 24  # цикл 24 * 5 с = 2 хв
    anomaly_step = phase - 5 if 6 <= phase <= 11 else 0

    for name, read in NODES.items():
        message = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "seq": seq,
            "metrics": read(seq, anomaly_step),
        }
        clients[name].publish(f"lab/v1/{name}/telemetry", json.dumps(message), qos=1)
