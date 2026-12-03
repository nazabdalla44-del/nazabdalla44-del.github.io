# 📱 Real-Time Object Detection (YOLOv8)

Two computer-vision tools: a webcam **phone detector** that shows an alert when a phone appears, and a **COCO object detector** with buttons for image upload or live camera.

## How it works
- Ultralytics YOLOv8-nano pretrained on COCO
- OpenCV for webcam frames and drawing boxes
- Tkinter launcher for the COCO detector

## Results
- Detects 80 COCO object classes in real time

## Run it
```bash
pip install -r requirements.txt
python phone_detector.py
python coco_object_detector.py
```

## Tested ✅
Checked and run in November 2026.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
