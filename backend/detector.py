
import cv2
import torch
import requests

from ultralytics import YOLO
from collections import defaultdict
from datetime import datetime, timezone

# ---------------- CONFIGURATION ----------------

RTSP_URL = "rtsp://127.0.0.1:8554/traffic"

API_URL = "http://127.0.0.1:8000/events"

CAMERA_ID = "CAMERA_01"

MODEL_NAME = "yolo11n.pt"

CONFIDENCE = 0.35
IMAGE_SIZE = 480

VEHICLE_CLASSES = [2, 3, 5, 7]

VEHICLE_NAMES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

DEVICE = 0 if torch.cuda.is_available() else "cpu"

# ---------------- COLOUR CLASSIFICATION ----------------

def classify_color(frame, box):

    x1, y1, x2, y2 = map(int, box)

    height, width = frame.shape[:2]

    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(width, x2)
    y2 = min(height, y2)

    crop = frame[y1:y2, x1:x2]

    if crop.size == 0:
        return "Unknown"

    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)

    h, w = hsv.shape[:2]

    # Use central area to reduce background influence
    center = hsv[
        h // 4: 3 * h // 4,
        w // 4: 3 * w // 4
    ]

    hue = center[:, :, 0]
    saturation = center[:, :, 1]
    value = center[:, :, 2]

    median_s = float(saturation.mean())
    median_v = float(value.mean())
    median_h = float(hue.mean())

    if median_v < 50:
        return "Black"

    if median_s < 35:
        if median_v > 190:
            return "White"
        return "Gray"

    if median_h < 10 or median_h > 170:
        return "Red"

    elif 10 <= median_h < 25:
        return "Orange"

    elif 25 <= median_h < 35:
        return "Yellow"

    elif 35 <= median_h < 85:
        return "Green"

    elif 85 <= median_h < 130:
        return "Blue"

    elif 130 <= median_h <= 170:
        return "Purple"

    return "Unknown"


# ---------------- TRACKING DATA ----------------

previous_positions = {}

counted_ids = set()

vehicle_totals = defaultdict(int)

print("Loading YOLO model...")

model = YOLO(MODEL_NAME)

print("Device:", DEVICE)

print("Connecting to RTSP stream...")


# ---------------- DETECTION PIPELINE ----------------

results = model.track(
    source=RTSP_URL,
    stream=True,
    persist=True,
    tracker="bytetrack.yaml",
    conf=CONFIDENCE,
    imgsz=IMAGE_SIZE,
    classes=VEHICLE_CLASSES,
    device=DEVICE,
    verbose=False
)

for result in results:

    frame = result.orig_img.copy()

    height, width = frame.shape[:2]

    # Horizontal counting line
    line_y = int(height * 0.55)

    cv2.line(
        frame,
        (0, line_y),
        (width, line_y),
        (0, 255, 255),
        2
    )

    boxes = result.boxes

    if boxes is not None and boxes.id is not None:

        ids = boxes.id.int().cpu().tolist()

        classes = boxes.cls.int().cpu().tolist()

        coordinates = boxes.xyxy.cpu().numpy()

        for track_id, class_id, box in zip(
            ids, classes, coordinates
        ):

            if class_id not in VEHICLE_NAMES:
                continue

            x1, y1, x2, y2 = map(int, box)

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            vehicle_type = VEHICLE_NAMES[class_id]

            color = classify_color(frame, box)

            previous_y = previous_positions.get(track_id)

            # Detect crossing direction
            if previous_y is not None and track_id not in counted_ids:

                crossed_down = (
                    previous_y < line_y <= center_y
                )

                crossed_up = (
                    previous_y > line_y >= center_y
                )

                if crossed_down or crossed_up:

                    direction = (
                        "DOWN" if crossed_down else "UP"
                    )

                    counted_ids.add(track_id)

                    vehicle_totals[vehicle_type] += 1

                    event = {
                        "camera_id": CAMERA_ID,
                        "vehicle_id": track_id,
                        "vehicle_type": vehicle_type,
                        "color": color,
                        "direction": direction,
                        "crossing_line": "LINE_01",
                        "event_timestamp": datetime.now(
                            timezone.utc
                        ).isoformat()
                    }

                    try:
                        response = requests.post(
                            API_URL,
                            json=event,
                            timeout=2
                        )

                        response.raise_for_status()

                        print("Vehicle event:", event)

                    except requests.RequestException as error:
                        print("API error:", error)

            previous_positions[track_id] = center_y

    # Draw YOLO annotations
    output = result.plot()

    cv2.line(
        output,
        (0, line_y),
        (width, line_y),
        (0, 255, 255),
        2
    )

    # Display live analytics
    cv2.rectangle(
        output,
        (10, 10),
        (320, 160),
        (0, 0, 0),
        -1
    )

    cv2.putText(
        output,
        "VEHICLE ANALYTICS",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 255),
        2
    )

    y = 75

    for name in ["Car", "Motorcycle", "Bus", "Truck"]:

        text = f"{name}: {vehicle_totals[name]}"

        cv2.putText(
            output,
            text,
            (20, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )

        y += 23

    cv2.imshow("Vehicle Analytics", output)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cv2.destroyAllWindows()
