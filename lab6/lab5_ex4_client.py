import requests

BASE_URL = "https://eea989ca-000e-404a-9cee-6758fa77672f.deepnoteproject.com"

response = requests.get(f"{BASE_URL}/status", timeout=30)

if response.status_code != 200 or response.json().get("status") != "online":
    print("Server is not available")
    raise SystemExit(1)

response = requests.post(
    f"{BASE_URL}/sensors",
    json={"mac_address": "0x020000364106"},
    timeout=30
)
print("POST:", response.status_code, response.json())

response = requests.get(f"{BASE_URL}/sensors", timeout=30)
print("GET:", response.status_code, response.json())

response = requests.get(
    f"{BASE_URL}/sensors",
    params={"min_t_samples": 10},
    timeout=30
)
print("Filtered GET:", response.status_code, response.json())

mac = "0x020000364106"
url = f"{BASE_URL}/sensor/{mac}"

response = requests.get(url, timeout=30)
response.raise_for_status()
print("Sensor GET:", response.status_code, response.json())

sensor = response.json()

if sensor["t_samples"] != 0 or sensor["h_samples"] != 0:
    raise RuntimeError("Test sensor contains measurements")

response = requests.put(
    url,
    json={
        "t_retention": 172800000,
        "h_retention": 86400000
    },
    timeout=30
)
response.raise_for_status()
print("PUT:", response.status_code, response.json())

response = requests.get(url, timeout=30)
print("Updated sensor:", response.status_code, response.json())

response = requests.delete(url, timeout=30)
response.raise_for_status()
print("DELETE:", response.status_code, response.json())

response = requests.get(url, timeout=30)
print("After deletion:", response.status_code, response.json())