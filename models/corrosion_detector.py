from ultralytics import YOLO

import cv2


# --------------------------------------------------
# LOAD CORROSION DETECTION MODEL
# --------------------------------------------------

model = YOLO(

    "models/trained/rust/corrosion_best.pt"
)


# --------------------------------------------------
# DETECT CORROSION
# --------------------------------------------------

def detect_corrosion(

    image_path,

    conf=0.40,

    iou=0.30
):

    # --------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------

    if isinstance(

        image_path,

        str
    ):

        image = cv2.imread(
            image_path
        )

    else:

        image = image_path

    # --------------------------------------------------
    # SAFETY CHECK
    # --------------------------------------------------

    if image is None:

        return []

    # --------------------------------------------------
    # RESIZE IMAGE
    # HUGE LATENCY REDUCTION
    # --------------------------------------------------

    image = cv2.resize(

        image,

        (960, 540)
    )

    # --------------------------------------------------
    # RUN YOLO INFERENCE
    # --------------------------------------------------

    results = model(

        image,

        conf=conf,

        iou=iou,

        verbose=False
    )

    # --------------------------------------------------
    # RETURN RESULTS
    # --------------------------------------------------

    return results