
import cv2
import torch
from ultralytics import YOLO

# Select GPU if CUDA is available
DEVICE = 0 if torch.cuda.is_available() else "cpu"

print("Loading YOLO11n model...")
print("Using GPU:", torch.cuda.get_device_name(0) if DEVICE == 0 else "CPU")

# Load YOLO model
model = YOLO("yolo11n.pt")

# COCO vehicle class IDs
VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

RTSP_URL = "rtsp://localhost:8554/traffic"

# Connect to MediaMTX RTSP stream
cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("ERROR: Could not connect to RTSP stream.")
    raise SystemExit(1)

print("Connected! Starting YOLO + ByteTrack...")
print("Press Q to close the window.")

while True:

    ret, frame = cap.read()

    if not ret:
        print("Unable to read frame.")
        break

    frame = cv2.resize(frame, (1280, 720))

    # Detect and track vehicles
    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        device=DEVICE,
        imgsz=640,
        conf=0.35,
        verbose=False
    )

    visible_vehicles = 0

    for result in results:

        boxes = result.boxes

        # Tracking IDs may be unavailable in some frames
        if boxes is None or boxes.id is None:
            continue

        track_ids = boxes.id.int().cpu().tolist()
        classes = boxes.cls.int().cpu().tolist()
        confidences = boxes.conf.cpu().tolist()
        coordinates = boxes.xyxy.int().cpu().tolist()

        for box, class_id, confidence, track_id in zip(
            coordinates, classes, confidences, track_ids
        ):

            # Only process vehicles
            if class_id not in VEHICLE_CLASSES:
                continue

            visible_vehicles += 1

            x1, y1, x2, y2 = box

            label = (
                f"{VEHICLE_CLASSES[class_id]} "
                f"ID:{track_id} {confidence:.2f}"
            )

            # Draw bounding box
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            # Display class, ID and confidence
            cv2.putText(
                frame,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

    # Display currently visible tracked vehicles
    cv2.putText(
        frame,
        f"Visible tracked vehicles: {visible_vehicles}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 255),
        2
    )

    cv2.imshow("YOLO11 + ByteTrack Vehicle Tracking", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

print("Vehicle tracking stopped.")
