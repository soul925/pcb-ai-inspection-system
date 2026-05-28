import cv2
import numpy as np
import json

# Load images
template = cv2.imread(
    "../DeepPCB/PCBData/group00041/00041/00041000_temp.jpg"
)

test = cv2.imread(
    "../DeepPCB/PCBData/group00041/00041/00041000_test.jpg"
)

# Compute difference
difference = cv2.absdiff(template, test)

# Convert to grayscale
gray = cv2.cvtColor(difference, cv2.COLOR_BGR2GRAY)

# Threshold
_, thresh = cv2.threshold(gray, 30, 255, cv2.THRESH_BINARY)

# Find contours
contours, _ = cv2.findContours(
    thresh,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

# Draw boxes
output = test.copy()

# Store defect metadata
defects = []

for contour in contours:

    area = cv2.contourArea(contour)

    # Ignore tiny noise
    if area > 20:

        x, y, w, h = cv2.boundingRect(contour)

        # Draw rectangle
        cv2.rectangle(
            output,
            (x, y),
            (x + w, y + h),
            (0, 0, 255),
            2
        )

        # Save defect metadata
        defect_data = {
            "x": int(x),
            "y": int(y),
            "width": int(w),
            "height": int(h),
            "area": float(area)
        }

        defects.append(defect_data)

# Save result image
cv2.imwrite("../outputs/defect_boxes.jpg", output)

# Save defect metadata
with open("../outputs/defects.json", "w") as file:
    json.dump(defects, file, indent=4)

print("Defect localization complete")
print("Defect metadata saved")