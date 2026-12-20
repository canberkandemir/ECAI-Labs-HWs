import time
from simulated_measurement import start_measurements, stop_measurements
from device_actions import execute_action
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
from moonshine_voice import MicTranscriber, ModelArch

model_dir = Path(__file__).parent / "results"

labels = json.loads(
    (model_dir / "labels.json").read_text(encoding="utf-8")
)

tokenizer = Tokenizer.from_file(
    str(model_dir / "tokenizer.json")
)

options = ort.SessionOptions()
options.intra_op_num_threads = 1
options.inter_op_num_threads = 1

session = ort.InferenceSession(
    str(model_dir / "intent_classifier.onnx"),
    sess_options=options,
    providers=["CPUExecutionProvider"]
)

def predict_intent(text):
    encoded = tokenizer.encode(text)

    input_ids = np.asarray([encoded.ids], dtype=np.int64)
    attention_mask = np.asarray(
        [encoded.attention_mask], dtype=np.int64
    )

    logits = session.run(
        ["logits"],
        {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        }
    )[0][0]

    probabilities = np.exp(logits - np.max(logits))
    probabilities /= probabilities.sum()

    class_id = int(np.argmax(probabilities))

    return labels[class_id], probabilities[class_id]


def show_partial(text):
    print(f"\r{text}", end="", flush=True)


def show_line(line):
    transcript = line.text

    if not transcript.strip():
        return

    intent, confidence = predict_intent(transcript)

    print(f"\nTranscript: {transcript}")
    print(f"Intent: {intent}")
    print(f"Confidence: {confidence:.1%}")
    execute_action(intent)


mic = (
    MicTranscriber()
    .language("en")
    .model_arch(ModelArch.TINY_STREAMING)
    .on_text(show_partial)
    .on_line(show_line)
)

mic.load()
start_measurements()

with mic:
    mic.start()

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        mic.stop()

stop_measurements()
