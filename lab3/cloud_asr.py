import sounddevice as sd
import numpy as np
import requests
import base64

from time import time
from scipy.signal import resample_poly

API_URL = "https://49eaa5b5-3d28-46ae-8c1d-095c4de40802.deepnoteproject.com/predict"

store_audio = True

def callback(indata, frames, callback_time, status):
    global store_audio

    if status:
        print(f"Audio status: {status}")

    if store_audio:
        audio = indata.flatten().astype(np.float32) / 2**31
        audio_16k = resample_poly(audio, 1, 3).astype(np.float32)

        encoded = base64.b64encode(audio_16k.tobytes()).decode("utf-8")

        try:
            start = time()

            response = requests.post(
                API_URL,
                json={
                    "input": encoded,
                    "sampling_rate": 16000
                },
                timeout=30
            )

            latency = (time() - start) * 1000
            response.raise_for_status()

            print("Transcription:", response.json()["output"])
            print(f"Latency: {latency:.2f} ms")

        except requests.RequestException as error:
            print("Request error:", error)

with sd.InputStream(
    device=1,
    channels=1,
    dtype="int32",
    samplerate=48000,
    blocksize=48000,
    callback=callback,
):
    while True:
        key = input("Press Q to stop or P to pause/resume: ")

        if key in ("q", "Q"):
            print("Stop recording.")
            break

        if key in ("p", "P"):
            store_audio = not store_audio
