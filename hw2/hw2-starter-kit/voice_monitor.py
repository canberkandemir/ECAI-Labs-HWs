import argparse
import json
import os
import time
import uuid
from datetime import datetime
from getpass import getpass
from pathlib import Path
from threading import Lock

import adafruit_dht
import numpy as np
import onnxruntime as ort
import redis
from board import D4
from moonshine_voice import MicTranscriber, ModelArch
from tokenizers import Tokenizer


REDIS_HOST = os.getenv("REDIS_HOST", "impulse-artisanal-magnetic-58409.db.redis.io")
REDIS_PORT = int(os.getenv("REDIS_PORT", "19677"))
REDIS_USERNAME = os.getenv("REDIS_USERNAME", "default")

MIN_INTERVAL = 1.0
MAX_INTERVAL = 5.0

cloud_enabled = True
sampling_interval = 2.0
state_lock = Lock()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Voice-controlled temperature and humidity monitor"
    )

    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--model-dir", type=Path, default=Path("results"))
    parser.add_argument("--interval", type=float, default=2.0)

    args = parser.parse_args()

    if not 0.0 <= args.threshold <= 1.0:
        parser.error("Threshold must be between 0 and 1.")

    if not np.isfinite(args.interval):
        parser.error("Interval must be finite.")

    return args


def load_models(model_dir):
    providers = ["CPUExecutionProvider"]

    gatekeeper = ort.InferenceSession(
        str(model_dir / "gatekeeper_opt.onnx"),
        providers=providers
    )

    classifier = ort.InferenceSession(
        str(model_dir / "intent_classifier_opt.onnx"),
        providers=providers
    )

    gate_tokenizer = Tokenizer.from_file(
        str(model_dir / "gatekeeper_assets" / "tokenizer.json")
    )

    intent_tokenizer = Tokenizer.from_file(
        str(model_dir / "tokenizer.json")
    )

    with open(model_dir / "labels.json") as f:
        labels = json.load(f)

    return (
        gatekeeper, classifier,
        gate_tokenizer, intent_tokenizer, labels
    )


def inference(session, tokenizer, text):
    encoded = tokenizer.encode(text)

    inputs = {
        "input_ids": np.array(
            [encoded.ids], dtype=np.int64
        ),
        "attention_mask": np.array(
            [encoded.attention_mask], dtype=np.int64
        )
    }

    return session.run(None, inputs)[0][0]


def classify_intent(text, models, threshold):
    gate, clf, gate_tok, clf_tok, labels = models

    logits = inference(gate, gate_tok, text)

    exp = np.exp(logits - np.max(logits))
    p_supported = float(exp[1] / exp.sum())

    if p_supported < threshold:
        return "unknown", p_supported

    logits = inference(clf, clf_tok, text)
    intent = labels[int(np.argmax(logits))]

    return intent, p_supported


def execute_command(intent):
    global cloud_enabled, sampling_interval

    with state_lock:
        if intent == "enable_cloud":
            if cloud_enabled:
                print("Cloud telemetry already enabled.")
            else:
                cloud_enabled = True
                print("Cloud telemetry enabled.")

        elif intent == "disable_cloud":
            if not cloud_enabled:
                print("Cloud telemetry already disabled.")
            else:
                cloud_enabled = False
                print("Cloud telemetry disabled.")

        elif intent == "increase_interval":
            if sampling_interval >= MAX_INTERVAL:
                print("Maximum sampling interval reached.")
            else:
                sampling_interval = min(
                    MAX_INTERVAL, sampling_interval + 1.0
                )
                print(f"Sampling interval: {sampling_interval:.1f} s")

        elif intent == "decrease_interval":
            if sampling_interval <= MIN_INTERVAL:
                print("Minimum sampling interval reached.")
            else:
                sampling_interval = max(
                    MIN_INTERVAL, sampling_interval - 1.0
                )
                print(f"Sampling interval: {sampling_interval:.1f} s")

        else:
            print("Unknown command. No device action executed.")


def main():
    global sampling_interval

    args = parse_args()

    sampling_interval = min(
        MAX_INTERVAL, max(MIN_INTERVAL, args.interval)
    )

    models = load_models(args.model_dir)

    print("ONNX models loaded.")
    print(f"Threshold: {args.threshold}")
    print(f"Sampling interval: {sampling_interval:.1f} s")

    password = os.getenv("REDIS_PASSWORD") or getpass("Redis password: ")

    redis_client = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        username=REDIS_USERNAME,
        password=password,
        socket_connect_timeout=5,
        socket_timeout=5
    )

    mac = uuid.getnode()
    mac_address = ":".join(
        f"{(mac >> shift) & 0xff:02x}"
        for shift in range(40, -1, -8)
    )

    def on_line(line):
        text = line.text.strip()

        if not text:
            return

        start = time.perf_counter()

        intent, probability = classify_intent(
            text, models, args.threshold
        )

        latency = (time.perf_counter() - start) * 1000

        print(f"\nTranscript: {text}")
        print(f"P(supported): {probability:.4f}")
        print(f"Intent: {intent}")
        print(f"Inference latency: {latency:.3f} ms")

        execute_command(intent)

    mic = (
        MicTranscriber()
        .language("en")
        .model_arch(ModelArch.TINY_STREAMING)
        .samplerate(48000)
        .channels(1)
        .blocksize(4800)
        .on_line(on_line)
    )

    sensor = None

    try:
        try:
            print("Redis connection:", redis_client.ping())
        except redis.RedisError as error:
            print(f"Redis unavailable: {error}. Will retry on upload.")
        print("MAC address:", mac_address)

        mic.load()

        with mic:
            mic.start()
            print("Voice monitor started. Listening...")

            try:
                while True:
                    try:
                        if sensor is None:
                            sensor = adafruit_dht.DHT11(D4)
                        temperature = sensor.temperature
                        humidity = sensor.humidity

                        if temperature is None or humidity is None:
                            raise RuntimeError("Invalid sensor reading.")

                        now = datetime.now()
                        timestamp = now.strftime(
                            "%Y-%m-%d %H:%M:%S.%f"
                        )
                        timestamp_ms = int(now.timestamp() * 1000)

                        print(
                            f"{timestamp} - "
                            f"{mac_address}:temperature = {temperature}"
                        )
                        print(
                            f"{timestamp} - "
                            f"{mac_address}:humidity = {humidity}"
                        )

                        with state_lock:
                            upload = cloud_enabled

                        if upload:
                            redis_client.ts().add(
                                f"{mac_address}:temperature",
                                timestamp_ms,
                                temperature
                            )

                            redis_client.ts().add(
                                f"{mac_address}:humidity",
                                timestamp_ms,
                                humidity
                            )
                        else:
                            print("Cloud telemetry is off.")

                    except RuntimeError as error:
                        print(f"Sensor reading error: {error}")
                        # Release GPIO4 before creating a fresh sensor next cycle.
                        if sensor is not None:
                            sensor.exit()
                            sensor = None

                    except redis.RedisError as error:
                        print(f"Redis error: {error}")

                    with state_lock:
                        delay = sampling_interval

                    time.sleep(delay)

            finally:
                mic.stop()

    except KeyboardInterrupt:
        print("\nStopping voice monitor...")

    finally:
        if sensor is not None:
            sensor.exit()

        redis_client.close()
        print("Resources released.")


if __name__ == "__main__":
    main()
