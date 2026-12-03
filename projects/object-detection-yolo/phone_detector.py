import cv2
from ultralytics import YOLO

# ----------------------------------------
# Load the YOLOv8 model
# ----------------------------------------
# The first time you run this, it will automatically
# download yolov8n.pt from Ultralytics.
model = YOLO("yolov8n.pt")

# ----------------------------------------
# Open webcam
# ----------------------------------------
cap = cv2.VideoCapture(0)

# Check if webcam opened successfully
if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

# COCO class ID for Cell Phone
PHONE_CLASS_ID = 67

print("Press Q to quit.")

while True:

    # Read frame from webcam
    success, frame = cap.read()

    if not success:
        break

    # Run object detection
    results = model(frame, verbose=False)

    phone_detected = False

    # Go through detections
    for result in results:

        boxes = result.boxes

        for box in boxes:

            class_id = int(box.cls[0])

            confidence = float(box.conf[0])

            # Detect only cell phones
            if class_id == PHONE_CLASS_ID and confidence > 0.45:

                phone_detected = True

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Green rectangle
                cv2.rectangle(frame,
                              (x1, y1),
                              (x2, y2),
                              (0, 255, 0),
                              2)

                label = f"Cell Phone {confidence:.2f}"

                cv2.putText(frame,
                            label,
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 255, 0),
                            2)

    # Alert if phone detected
    if phone_detected:

        cv2.putText(frame,
                    "ALERT: CELL PHONE DETECTED!",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    3)

    # Show webcam
    cv2.imshow("Phone Detector", frame)

    # Quit with Q
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()