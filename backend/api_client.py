
import requests
from datetime import datetime

API_URL = "http://127.0.0.1:8000/events"


def send_vehicle_event(
    track_id,
    vehicle_type,
    color=None,
    direction=None,
    crossing_line="Line_1",
    camera_id="camera_1"
):
    event_data = {
        "vehicle_id": track_id,
        "vehicle_type": vehicle_type,
        "color": color,
        "direction": direction,
        "crossing_line": crossing_line,
        "event_timestamp": datetime.now().astimezone().isoformat(),
        "camera_id": camera_id
    }

    try:
        response = requests.post(
            API_URL,
            json=event_data,
            timeout=5
        )

        response.raise_for_status()

        result = response.json()

        print("Vehicle event sent successfully!")
        print("Database event ID:", result["event_id"])

        return True

    except requests.RequestException as error:
        print("API communication error:", error)
        return False
