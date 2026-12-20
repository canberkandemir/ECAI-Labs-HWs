cloud_enabled = False
sampling_interval = 2

def execute_action(intent):
    global cloud_enabled, sampling_interval

    if intent == "enable_cloud":
        cloud_enabled = True

    elif intent == "disable_cloud":
        cloud_enabled = False

    elif intent == "increase_interval":
        sampling_interval += 1

    elif intent == "decrease_interval":
        sampling_interval = max(1, sampling_interval - 1)

    elif intent == "unknown":
        print("No action executed.")

    print(f"Cloud enabled: {cloud_enabled}")
    print(f"Sampling interval: {sampling_interval} seconds")
