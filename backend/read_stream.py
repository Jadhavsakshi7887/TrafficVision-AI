
import os

# Configure RTSP to use TCP transport
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"

import cv2

RTSP_URL = "rtsp://localhost:8554/traffic"


def main():
    print("Connecting to MediaMTX RTSP stream...")

    # Connect to the RTSP stream
    cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)

    if not cap.isOpened():
        print("ERROR: Could not connect to RTSP stream.")
        print("Check whether FFmpeg and MediaMTX are running.")
        return

    print("Connected successfully!")
    print("Reading video frames...")

    frame_count = 0

    try:
        while True:
            # Read one frame from the stream
            ret, frame = cap.read()

            if not ret:
                print("Unable to receive frame. Stopping.")
                break

            frame_count += 1

            height, width = frame.shape[:2]

            # Display frame information
            if frame_count % 50 == 0:
                print(
                    f"Frames received: {frame_count} | "
                    f"Resolution: {width}x{height}"
                )

            # Resize preview to reduce display overhead
            preview_width = 960
            preview_height = int(height * preview_width / width)

            preview = cv2.resize(
                frame,
                (preview_width, preview_height)
            )

            cv2.imshow("Vehicle Analytics - RTSP Stream", preview)

            # Press Q to exit
            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("Stopping video...")
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"Total frames received: {frame_count}")


if __name__ == "__main__":
    main()
