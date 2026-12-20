import json
import math
import time
import uuid
import threading

import adafruit_dht
import paho.mqtt.client as mqtt
from board import D4


BROKER = "broker.emqx.io"
PORT = 1883

MAC_ADDRESS = hex(uuid.getnode())

TELEMETRY_TOPIC = "ecai27/group13/telemetry"
CONFIG_TOPIC = f"ecai27/group13/config/{MAC_ADDRESS}"

sampling_interval = 5
temp_threshold = 25.0

config_lock = threading.Lock()
config_changed = threading.Event()


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker")
        client.subscribe(CONFIG_TOPIC)
        print("Subscribed to:", CONFIG_TOPIC)
    else:
        print("Connection failed:", reason_code)


def on_message(client, userdata, message):
    global sampling_interval, temp_threshold

    try:
        config = json.loads(message.payload.decode("utf-8"))

        if not isinstance(config, dict):
            raise ValueError("Invalid configuration format")

        interval = config["sampling_interval"]
        threshold = config["temp_threshold"]

        if type(interval) is not int or not 1 <= interval <= 30:
            raise ValueError("Invalid sampling interval")

        if type(threshold) not in (int, float):
            raise ValueError("Invalid temperature threshold")

        if not math.isfinite(threshold):
            raise ValueError("Threshold must be finite")

        with config_lock:
            sampling_interval = interval
            temp_threshold = float(threshold)
            config_changed.set()

        print("Configuration updated:", config)

    except (ValueError, KeyError, TypeError, OverflowError) as error:
        print("Invalid configuration:", error)


def main():
    sensor = adafruit_dht.DHT11(D4)

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER, PORT)
        client.loop_start()

        print("MAC address:", MAC_ADDRESS)
        print("Telemetry topic:", TELEMETRY_TOPIC)

        while True:
            cycle_start = time.monotonic()

            try:
                temperature = sensor.temperature
                humidity = sensor.humidity

                if temperature is None or humidity is None:
                    raise RuntimeError("Invalid sensor reading")

                with config_lock:
                    config = {
                        "sampling_interval": sampling_interval,
                        "temp_threshold": temp_threshold
                    }

                payload = {
                    "mac_address": MAC_ADDRESS,
                    "timestamp_ms": int(time.time() * 1000),
                    "temperature": float(temperature),
                    "humidity": float(humidity),
                    "config": config
                }

                message = json.dumps(payload)

                result = client.publish(TELEMETRY_TOPIC, message)

                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    print("Published:", message)
                else:
                    print("Publish failed:", result.rc)

            except RuntimeError as error:
                print("Sensor error:", error)
                sensor.exit()
                sensor = adafruit_dht.DHT11(D4)

            while True:
                with config_lock:
                    config_changed.clear()
                    interval = sampling_interval

                remaining = interval - (time.monotonic() - cycle_start)

                if remaining <= 0:
                    break

                if not config_changed.wait(remaining):
                    break

    except KeyboardInterrupt:
        print("\nStopping edge node...")

    finally:
        client.disconnect()
        client.loop_stop()
        sensor.exit()
        print("Resources released.")


if __name__ == "__main__":
    main()
