
import cv2
import torch
from ultralytics import YOLO

DEVICE = 0 if torch.cuda.is_available() else "cpu"

model = YOLO("yolo11n.pt")

VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

RTSP_URL = "rtsp://localhost:8554/traffic"

LINE_Y = 400

# Previous center positions of vehicles
previous_positions = {}

# IDs already counted
counted_ids = set()

# Direction counts
direction_counts = {
    "Down": 0,
    "Up": 0
}

# Vehicle type counts
vehicle_counts = {
    "Car": 0,
    "Motorcycle": 0,
    "Bus": 0,
    "Truck": 0
}

cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("ERROR: Cannot connect to RTSP stream.")
    raise SystemExit(1)

print("Vehicle direction detection started...")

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

        ids = boxes.id.int().cpu().tolist()
        classes = boxes.cls.int().cpu().tolist()
        coordinates = boxes.xyxy.int().cpu().tolist()

        for box, class_id, track_id in zip(
            coordinates, classes, ids
        ):

            if class_id not in VEHICLE_CLASSES:
                continue

            x1, y1, x2, y2 = box

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            direction = ""

            if track_id in previous_positions:

                previous_y = previous_positions[track_id]

                # Vehicle moves downward
                if previous_y < LINE_Y <= center_y:
                    direction = "Down"

                # Vehicle moves upward
                elif previous_y > LINE_Y >= center_y:
                    direction = "Up"

                if direction and track_id not in counted_ids:

                    counted_ids.add(track_id)

                    direction_counts[direction] += 1

                    vehicle_name = VEHICLE_CLASSES[class_id]
                    vehicle_counts[vehicle_name] += 1

                    print(
                        f"ID {track_id} | {vehicle_name} | "
                        f"Direction: {direction}"
                    )

            previous_positions[track_id] = center_y

            # Draw vehicle box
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

            label = f"{VEHICLE_CLASSES[class_id]} ID:{track_id}"

            cv2.putText(
                frame,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

    # Display dashboard information
    total = sum(direction_counts.values())

    cv2.putText(
        frame,
        f"Total Vehicles: {total}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 0, 255),
        2
    )

    cv2.putText(
        frame,
        f"Down: {direction_counts['Down']}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Up: {direction_counts['Up']}",
        (20, 115),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 0),
        2
    )

    y_offset = 160

    for vehicle, count in vehicle_counts.items():

        cv2.putText(
            frame,
            f"{vehicle}: {count}",
            (20, y_offset),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2
        )

        y_offset += 30

    cv2.imshow("Vehicle Direction Analytics", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("\nFinal Results")
print("Direction counts:", direction_counts)
print("Vehicle counts:", vehicle_counts)
print("Total:", sum(direction_counts.values()))
