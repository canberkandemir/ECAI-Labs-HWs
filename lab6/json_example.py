import json

sensor_data = {
    "device_id": "0xf0b61e0bfe09",
    "active": True,
    "readings": [22.4, 22.5, 22.7],
    "metadata": {"unit": "Celsius", "floor": 2}
}

# Encoding: Python dict -> JSON string
json_str = json.dumps(sensor_data, indent=2)
print("Type:", type(json_str))
print(json_str)

# Decoding: JSON string -> Python dict
parsed_dict = json.loads(json_str)

print("Type:", type(parsed_dict))
print("Device ID:", parsed_dict["device_id"])
print("First reading:", parsed_dict["readings"][0])
print("Floor:", parsed_dict["metadata"]["floor"])

# Save to a file
with open("sensor.json", "w") as f:
    json.dump(sensor_data, f, indent=2)

# Load from a file
with open("sensor.json", "r") as f:
    loaded_from_file = json.load(f)