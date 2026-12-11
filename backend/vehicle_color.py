
import cv2
import torch
import numpy as np
from ultralytics import YOLO

DEVICE = 0 if torch.cuda.is_available() else "cpu"

model = YOLO("yolo11n.pt")

VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}


def detect_vehicle_color(frame, box):

    x1, y1, x2, y2 = box

    height, width = frame.shape[:2]

    # Keep coordinates inside frame boundaries
    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(width, x2)
    y2 = min(height, y2)

    # Crop vehicle region
    vehicle = frame[y1:y2, x1:x2]

    if vehicle.size == 0:
        return "Unknown"

    # Remove some background near bounding-box edges
    h, w = vehicle.shape[:2]

    crop = vehicle[
        int(h * 0.25):int(h * 0.85),
        int(w * 0.15):int(w * 0.85)
    ]

    if crop.size == 0:
        crop = vehicle

    # Convert to HSV colour space
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)

    # Calculate average colour
    mean_h, mean_s, mean_v = np.mean(hsv, axis=(0, 1))

    # Basic colour classification
    if mean_v < 65:
        return "Black"

    elif mean_s < 35 and mean_v > 190:
        return "White"

    elif mean_s < 40:
        return "Grey"

    elif mean_h < 10 or mean_h > 170:
        return "Red"

    elif 10 <= mean_h < 25:
        return "Orange"

    elif 25 <= mean_h < 35:
        return "Yellow"

    elif 35 <= mean_h < 85:
        return "Green"

    elif 85 <= mean_h < 130:
        return "Blue"

    elif 130 <= mean_h <= 170:
        return "Purple"

    return "Unknown"


RTSP_URL = "rtsp://localhost:8554/traffic"

cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("ERROR: Cannot connect to RTSP stream.")
    raise SystemExit(1)

print("Starting vehicle colour classification...")

while True:

    ret, frame = cap.read()

    if not ret:
        print("Unable to read frame.")
        break

    frame = cv2.resize(frame, (1280, 720))

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        device=DEVICE,
        imgsz=640,
        conf=0.35,
        verbose=False
    )

    for result in results:

        boxes = result.boxes

        if boxes is None or boxes.id is None:
            continue

        ids = boxes.id.int().cpu().tolist()
        classes = boxes.cls.int().cpu().tolist()
        coordinates = boxes.xyxy.int().cpu().tolist()

        for box, class_id, track_id in zip(
            coordinates, classes, ids
        ):

            if class_id not in VEHICLE_CLASSES:
                continue

            x1, y1, x2, y2 = box

            color_name = detect_vehicle_color(frame, box)

            label = (
                f"{VEHICLE_CLASSES[class_id]} "
                f"ID:{track_id} {color_name}"
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )

    cv2.imshow("Vehicle Colour Classification", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("Colour classification stopped.")
