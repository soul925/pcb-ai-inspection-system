import os
import shutil
import random

SOURCE_DIR = "../DeepPCB/PCBData"

IMG_WIDTH = 640
IMG_HEIGHT = 640

TRAIN_IMG = "../dataset/images/train"
VAL_IMG = "../dataset/images/val"

TRAIN_LABEL = "../dataset/labels/train"
VAL_LABEL = "../dataset/labels/val"

for folder in [
    TRAIN_IMG,
    VAL_IMG,
    TRAIN_LABEL,
    VAL_LABEL
]:
    os.makedirs(folder, exist_ok=True)

all_files = []

for group in os.listdir(SOURCE_DIR):

    group_path = os.path.join(SOURCE_DIR, group)

    if not os.path.isdir(group_path):
        continue

    inner = group.replace("group", "")

    image_folder = os.path.join(group_path, inner)

    annotation_folder = os.path.join(
        group_path,
        f"{inner}_not"
    )

    if not os.path.exists(image_folder):
        continue

    if not os.path.exists(annotation_folder):
        continue

    for file_name in os.listdir(image_folder):

        if not file_name.endswith("_test.jpg"):
            continue

        base_name = file_name.replace(".jpg", "")

        image_path = os.path.join(
            image_folder,
            file_name
        )

        annotation_path = os.path.join(
            annotation_folder,
            base_name.replace("_test", "") + ".txt"
        )

        if not os.path.exists(annotation_path):
            continue

        all_files.append(
            (
                image_path,
                annotation_path,
                base_name
            )
        )

random.shuffle(all_files)

split_index = int(len(all_files) * 0.85)

train_files = all_files[:split_index]
val_files = all_files[split_index:]

def process(files, img_out, label_out):

    for image_path, annotation_path, base_name in files:

        shutil.copy(
            image_path,
            os.path.join(
                img_out,
                base_name + ".jpg"
            )
        )

        yolo_lines = []

        with open(annotation_path, "r") as file:

            for line in file:

                x1, y1, x2, y2, cls = map(
                    int,
                    line.strip().split()
                )

                cls -= 1

                x_center = ((x1 + x2) / 2) / IMG_WIDTH
                y_center = ((y1 + y2) / 2) / IMG_HEIGHT

                width = (x2 - x1) / IMG_WIDTH
                height = (y2 - y1) / IMG_HEIGHT

                yolo_lines.append(
                    f'{cls} {x_center} {y_center} {width} {height}'
                )

        with open(
            os.path.join(
                label_out,
                base_name + ".txt"
            ),
            "w"
        ) as file:

            file.write("\n".join(yolo_lines))

process(train_files, TRAIN_IMG, TRAIN_LABEL)
process(val_files, VAL_IMG, VAL_LABEL)

print("Dataset build complete")