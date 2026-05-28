import os

# Input annotation
input_file = "../DeepPCB/PCBData/group00041/00041_not/00041000.txt"

# Output YOLO label
output_file = "../outputs/00041000_yolo.txt"

# Image dimensions
img_width = 640
img_height = 640

converted_lines = []

with open(input_file, "r") as file:

    lines = file.readlines()

    for line in lines:

        x1, y1, x2, y2, cls = map(int, line.strip().split())

        # Convert to YOLO format
        x_center = ((x1 + x2) / 2) / img_width
        y_center = ((y1 + y2) / 2) / img_height

        width = (x2 - x1) / img_width
        height = (y2 - y1) / img_height

        yolo_line = f"{cls} {x_center} {y_center} {width} {height}"

        converted_lines.append(yolo_line)

# Save YOLO labels
with open(output_file, "w") as file:

    for line in converted_lines:
        file.write(line + "\n")

print("YOLO annotation conversion complete")