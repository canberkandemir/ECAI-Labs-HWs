import os
import time
import random
import csv
import threading
import redis
from pathlib import Path
from getpass import getpass

import device_actions

stop_event = threading.Event()
worker = None
client = None

def measure():
    path = Path(__file__).parent / "results/simulated_readings.csv"

    with path.open("a", newline="") as file:
        writer = csv.writer(file)

        if file.tell() == 0:
            writer.writerow([
                "timestamp", "temperature", "humidity",
                "interval", "cloud_uploaded"
            ])

        while not stop_event.is_set():
            temperature = round(random.uniform(24, 26), 1)
            humidity = round(random.uniform(15, 20), 1)
            timestamp = int(time.time() * 1000)
            interval = device_actions.sampling_interval
            uploaded = False

            if device_actions.cloud_enabled and client is not None:
                try:
                    client.ts().add(
                        "lab4:simulated:temperature",
                        timestamp, temperature
                    )
                    client.ts().add(
                        "lab4:simulated:humidity",
                        timestamp, humidity
                    )
                    uploaded = True
                except redis.RedisError as error:
                    print("Redis error:", error)

            writer.writerow([
                timestamp, temperature, humidity,
                interval, uploaded
            ])
            file.flush()

            print(
                f"\n[SIMULATED] Temperature: {temperature} C, "
                f"Humidity: {humidity}%, "
                f"Interval: {interval}s, "
                f"Cloud uploaded: {uploaded}"
            )

            stop_event.wait(interval)


def start_measurements():
    global client, worker
    if os.getenv("LAB4_OFFLINE") == "1":
        print("OFFLINE MODE: No Redis connection")
        worker = threading.Thread(target=measure, daemon=True)
        worker.start()
        return

    client = redis.Redis(
        host="impulse-artisanal-magnetic-58409.db.redis.io",
        port=19677,
        username="default",
        password=getpass("Redis password: ").strip(),
        socket_timeout=5,
        socket_connect_timeout=5
    )

    print("Redis Connected:", client.ping())

    worker = threading.Thread(target=measure, daemon=True)
    worker.start()


def stop_measurements():
    stop_event.set()

    if worker is not None:
        worker.join()

    if client is not None:
        client.close()
