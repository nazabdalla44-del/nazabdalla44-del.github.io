import cv2
from ultralytics import YOLO
from tkinter import Tk, Button, filedialog

# Load YOLOv8 model trained on COCO dataset
model = YOLO("yolov8n.pt")


def detect_image():
    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Images", "*.jpg *.jpeg *.png *.bmp *.webp")
        ]
    )

    if not file_path:
        return

    results = model(file_path)

    annotated = results[0].plot()

    cv2.imshow("COCO Detection - Image", annotated)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def detect_camera():
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Cannot open webcam")
        return

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        results = model(frame)

        annotated = results[0].plot()

        cv2.imshow("COCO Detection - Live Camera", annotated)

        key = cv2.waitKey(1)

        if key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


root = Tk()
root.title("COCO Object Detector")
root.geometry("350x180")

Button(
    root,
    text="Upload Image",
    font=("Arial", 14),
    command=detect_image,
    width=20
).pack(pady=15)

Button(
    root,
    text="Start Live Camera",
    font=("Arial", 14),
    command=detect_camera,
    width=20
).pack(pady=15)

Button(
    root,
    text="Exit",
    font=("Arial", 14),
    command=root.destroy,
    width=20
).pack(pady=15)

root.mainloop()