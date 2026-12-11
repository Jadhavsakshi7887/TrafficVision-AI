
import cv2
import torch
from ultralytics import YOLO
from api_client import send_vehicle_event

# GPU configuration
DEVICE = 0 if torch.cuda.is_available() else "cpu"

print("Loading YOLO11n...")
print("Using GPU:", torch.cuda.get_device_name(0) if DEVICE == 0 else "CPU")

model = YOLO("yolo11n.pt")

VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

RTSP_URL = "rtsp://localhost:8554/traffic"

# Virtual counting line
LINE_Y = 400
LINE_NAME = "Line_1"

# Previous vehicle positions
previous_positions = {}

# Prevent duplicate events for the same track ID
counted_ids = set()

# Vehicle counts
vehicle_counts = {
    "Car": 0,
    "Motorcycle": 0,
    "Bus": 0,
    "Truck": 0
}

cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("ERROR: Could not connect to RTSP stream.")
    raise SystemExit(1)

print("Connected! Starting live vehicle analytics...")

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

    # Draw counting line
    cv2.line(
        frame,
        (0, LINE_Y),
        (1280, LINE_Y),
        (0, 0, 255),
        3
    )

    for result in results:

        boxes = result.boxes

        if boxes is None or boxes.id is None:
            continue

        track_ids = boxes.id.int().cpu().tolist()
        classes = boxes.cls.int().cpu().tolist()
        coordinates = boxes.xyxy.int().cpu().tolist()

        for box, class_id, track_id in zip(
            coordinates, classes, track_ids
        ):

            if class_id not in VEHICLE_CLASSES:
                continue

            x1, y1, x2, y2 = box

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            vehicle_name = VEHICLE_CLASSES[class_id]

            # Draw bounding box
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.circle(
                frame,
                (center_x, center_y),
                5,
                (255, 0, 0),
                -1
            )

            label = f"{vehicle_name} ID:{track_id}"

            cv2.putText(
                frame,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # Check line crossing
            if track_id in previous_positions:

                previous_y = previous_positions[track_id]

                crossed_down = (
                    previous_y < LINE_Y <= center_y
                )

                if crossed_down and track_id not in counted_ids:

                    counted_ids.add(track_id)

                    vehicle_counts[vehicle_name] += 1

                    print(
                        f"\n{vehicle_name} ID {track_id} crossed {LINE_NAME}!"
                    )

                    print(
                        "Total vehicles:",
                        sum(vehicle_counts.values())
                    )

                    # Send event to FastAPI
                    success = send_vehicle_event(
                        track_id=track_id,
                        vehicle_type=vehicle_name,
                        color=None,
                        direction="Down",
                        crossing_line=LINE_NAME,
                        camera_id="camera_1"
                    )

                    if success:
                        print("Event successfully saved in PostgreSQL.")
                    else:
                        print("WARNING: Event could not be saved.")

            # Update previous position
            previous_positions[track_id] = center_y

    # Display total counts
    total = sum(vehicle_counts.values())

    cv2.putText(
        frame,
        f"Total Vehicles: {total}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 255),
        2
    )

    y_offset = 80

    for vehicle, count in vehicle_counts.items():

        cv2.putText(
            frame,
            f"{vehicle}: {count}",
            (20, y_offset),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

        y_offset += 35

    cv2.imshow(
        "Live Vehicle Analytics + Database Integration",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("\nFinal Vehicle Counts:")

for vehicle, count in vehicle_counts.items():
    print(f"{vehicle}: {count}")

print("Total:", sum(vehicle_counts.values()))
