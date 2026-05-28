import cv2
import json
from ultralytics import YOLO

# Load trained model
model = YOLO("../runs/detect/train-7/weights/best.pt")

# Open webcam
cap = cv2.VideoCapture(0)

# Defect counter
defect_count = 0

while True:

    # Read frame
    ret, frame = cap.read()

    if not ret:
        break

    # Run AI prediction
    results = model(frame)

    # Annotated frame
    annotated_frame = results[0].plot()

    # Extract detections
    detections = []

    boxes = results[0].boxes

    if boxes is not None:

        for box in boxes:

            cls = int(box.cls[0])
            conf = float(box.conf[0])

            x1, y1, x2, y2 = map(
                int,
                box.xyxy[0]
            )

            defect_data = {
                "class": cls,
                "confidence": conf,
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2
            }

            detections.append(defect_data)

            defect_count += 1

    # Save metadata
    with open("../outputs/live_defects.json", "w") as file:
        json.dump(detections, file, indent=4)

    # Show frame
    cv2.imshow(
        "Live PCB Inspection",
        annotated_frame
    )

    # Exit on Q
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()