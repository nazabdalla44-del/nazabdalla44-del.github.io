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

## Live demo (new)
`live/` runs the same YOLOv8-nano model in the browser: exported from Ultralytics to ONNX (416×416) and run with ONNX Runtime Web, with Ultralytics-style letterboxing and non-maximum suppression. It works on the live camera, an uploaded photo or a sample photo, and has a phone alarm mode like `phone_detector.py`. On the sample photo it finds the same bus and 4 people as Python. YOLOv8 is by Ultralytics, under the AGPL-3.0 license.
