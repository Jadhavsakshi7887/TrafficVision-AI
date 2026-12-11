
import cv2
import torch
from ultralytics import YOLO

# 1. Select GPU
DEVICE = 0 if torch.cuda.is_available() else "cpu"

print("Loading YOLO11n...")
print("Using GPU:", torch.cuda.get_device_name(0) if DEVICE == 0 else "CPU")

# 2. Load pretrained YOLO11 Nano model
model = YOLO("yolo11n.pt")

# 3. Vehicle classes in COCO dataset
VEHICLE_CLASSES = {
    2: "Car",
    3: "Motorcycle",
    5: "Bus",
    7: "Truck"
}

# 4. Connect to MediaMTX RTSP stream
RTSP_URL = "rtsp://localhost:8554/traffic"

cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

if not cap.isOpened():
    print("ERROR: Could not connect to RTSP stream.")
    exit()

print("Connected! Starting vehicle detection...")

while True:

    ret, frame = cap.read()

    if not ret:
        print("Unable to read frame.")
        break

    # Resize 4K frame to reduce GPU workload
    frame = cv2.resize(frame, (1280, 720))

    # 5. Run YOLO inference on GPU
    results = model.predict(
        frame,
        device=DEVICE,
        imgsz=640,
        conf=0.35,
        verbose=False
    )

    # 6. Draw vehicle bounding boxes
    vehicle_count = 0

    for result in results:

        for box in result.boxes:

            class_id = int(box.cls[0])

            if class_id not in VEHICLE_CLASSES:
                continue

            vehicle_count += 1

            confidence = float(box.conf[0])

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            label = f"{VEHICLE_CLASSES[class_id]} {confidence:.2f}"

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
                (0, 255, 0),
                2
            )

    # 7. Display current frame detection count
    cv2.putText(
        frame,
        f"Vehicles in current frame: {vehicle_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 255),
        2
    )

    cv2.imshow("YOLO11 Vehicle Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
