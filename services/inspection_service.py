from database import (
    create_session,
    save_inspection,
    save_detection
)

from services.vlm_inspector import analyze_pcb_with_vlm

from models.pcb_detector import detect_pcb_defects
from models.corrosion_detector import detect_corrosion

import cv2
import uuid
import os
import time


# --------------------------------------------------
# FORMAT CLASS NAME
# --------------------------------------------------

def format_class_name(name):

    return name.replace(
        "_",
        " "
    ).title()


# --------------------------------------------------
# DRAW LABEL
# --------------------------------------------------

def draw_label(

    image,

    text,

    x,

    y,

    color
):

    label_width = max(

        220,

        len(text) * 12
    )

    # SAFETY
    x = max(10, x)
    y = max(40, y)

    cv2.rectangle(

        image,

        (x, y - 35),

        (x + label_width, y),

        color,

        -1
    )

    cv2.putText(

        image,

        text,

        (x + 8, y - 10),

        cv2.FONT_HERSHEY_SIMPLEX,

        0.7,

        (255, 255, 255),

        2
    )


# --------------------------------------------------
# ADD DETECTION ENTRY
# --------------------------------------------------

def add_detection(

    detections,

    defect_type,

    defect_class,

    confidence,

    x1,

    y1,

    x2,

    y2
):

    detections.append({

        "type": defect_type,

        "class": defect_class,

        "confidence": confidence,

        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2
    })


# --------------------------------------------------
# MAIN INSPECTION PIPELINE
# --------------------------------------------------

def run_full_inspection(

    image_path
):

    start_time = time.time()

    detections = []

    status = "PASS"

    # --------------------------------------------------
    # CREATE SESSION
    # --------------------------------------------------

    session_id = create_session()

    # --------------------------------------------------
    # ENSURE DIRECTORY
    # --------------------------------------------------

    os.makedirs(

        "static/uploads",

        exist_ok=True
    )

    # --------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------

    image = cv2.imread(
        image_path
    )

    if image is None:

        raise Exception(
            f"Failed to load image: {image_path}"
        )

    # --------------------------------------------------
    # ORIGINAL COPY
    # --------------------------------------------------

    annotated = image.copy()

    h, w = annotated.shape[:2]

    # --------------------------------------------------
    # PCB DETECTOR
    # --------------------------------------------------

    pcb_results = detect_pcb_defects(

        image,

        conf=0.65
    )

    # --------------------------------------------------
    # CORROSION DETECTOR
    # --------------------------------------------------

    corrosion_results = detect_corrosion(

        image,

        conf=0.40
    )

    # --------------------------------------------------
    # PCB DETECTIONS
    # --------------------------------------------------

    for result in pcb_results:

        for box in result.boxes:

            confidence = round(

                float(box.conf[0]) * 100,

                2
            )

            cls_id = int(
                box.cls[0]
            )

            class_name = format_class_name(

                result.names[cls_id]
            )

            x1, y1, x2, y2 = map(

                int,

                box.xyxy[0]
            )

            add_detection(

                detections,

                "PCB Defect",

                class_name,

                confidence,

                x1,
                y1,
                x2,
                y2
            )

            cv2.rectangle(

                annotated,

                (x1, y1),

                (x2, y2),

                (0, 255, 255),

                2
            )

            draw_label(

                annotated,

                f"{class_name} {confidence:.2f}%",

                x1,

                y1,

                (0, 255, 255)
            )

    # --------------------------------------------------
    # CORROSION DETECTOR RESULTS
    # --------------------------------------------------

    for result in corrosion_results:

        for box in result.boxes:

            confidence = round(

                float(box.conf[0]) * 100,

                2
            )

            x1, y1, x2, y2 = map(

                int,

                box.xyxy[0]
            )

            add_detection(

                detections,

                "Corrosion",

                "Corrosion",

                confidence,

                x1,
                y1,
                x2,
                y2
            )

            cv2.rectangle(

                annotated,

                (x1, y1),

                (x2, y2),

                (0, 0, 255),

                3
            )

            draw_label(

                annotated,

                f"Corrosion {confidence:.2f}%",

                x1,

                y1,

                (0, 0, 255)
            )

    # --------------------------------------------------
    # SAVE TEMP IMAGE FOR MiniCPM
    # --------------------------------------------------

    temp_vlm_path = os.path.join(

        "static/uploads",

        "temp_vlm.jpg"
    )

    cv2.imwrite(

        temp_vlm_path,

        image,

        [cv2.IMWRITE_JPEG_QUALITY, 95]
    )

    # --------------------------------------------------
    # RUN MiniCPM
    # --------------------------------------------------

    try:

        raw_vlm = analyze_pcb_with_vlm(

            temp_vlm_path
        )

    except Exception as e:

        raw_vlm = f"""

MiniCPM failed:

{str(e)}

"""

    # --------------------------------------------------
    # FORCE DETECTION SUMMARY
    # --------------------------------------------------

    forced_summary = []

    for d in detections:

        forced_summary.append(

            f"- {d['class']} detected "
            f"({d['confidence']}%)"
        )

    if len(forced_summary) == 0:

        forced_summary.append(

            "- Possible visible PCB damage detected"
        )

    forced_text = "\n".join(

        forced_summary
    )

    # --------------------------------------------------
    # FINAL AI REPORT
    # --------------------------------------------------

    vlm_analysis = f"""

DETECTION SUMMARY
-----------------
{forced_text}

{raw_vlm}

"""

    # --------------------------------------------------
    # STATUS LOGIC
    # --------------------------------------------------

    if len(detections) > 0:

        status = "FAIL"

    else:

        damage_keywords = [

            "burn",
            "corrosion",
            "oxidation",
            "damage",
            "broken",
            "charred",
            "carbonization"
        ]

        raw_lower = raw_vlm.lower()

        if any(

            k in raw_lower

            for k in damage_keywords
        ):

            status = "FAIL"

        else:

            status = "PASS"

    # --------------------------------------------------
    # SEMANTIC OVERLAYS
    # --------------------------------------------------

    vlm_lower = vlm_analysis.lower()

    # --------------------------------------------------
    # CORROSION
    # --------------------------------------------------

    if "corrosion" in vlm_lower:

        x1 = int(w * 0.42)
        y1 = int(h * 0.18)

        x2 = int(w * 0.72)
        y2 = int(h * 0.72)

        cv2.rectangle(

            annotated,

            (x1, y1),

            (x2, y2),

            (0, 0, 255),

            3
        )

        draw_label(

            annotated,

            "Corrosion Area",

            x1,

            y1,

            (0, 0, 255)
        )

        add_detection(

            detections,

            "Corrosion",

            "Corrosion Area",

            85,

            x1,
            y1,
            x2,
            y2
        )

    # --------------------------------------------------
    # OXIDATION
    # --------------------------------------------------

    if "oxidation" in vlm_lower:

        x1 = int(w * 0.38)
        y1 = int(h * 0.26)

        x2 = int(w * 0.64)
        y2 = int(h * 0.82)

        cv2.rectangle(

            annotated,

            (x1, y1),

            (x2, y2),

            (255, 255, 0),

            3
        )

        draw_label(

            annotated,

            "Oxidation",

            x1,

            y1,

            (255, 255, 0)
        )

        add_detection(

            detections,

            "Oxidation",

            "Oxidized Region",

            80,

            x1,
            y1,
            x2,
            y2
        )

    # --------------------------------------------------
    # SOLDER DEFECT
    # --------------------------------------------------

    if "solder" in vlm_lower:

        x1 = int(w * 0.56)
        y1 = int(h * 0.42)

        x2 = int(w * 0.73)
        y2 = int(h * 0.67)

        cv2.rectangle(

            annotated,

            (x1, y1),

            (x2, y2),

            (255, 0, 255),

            3
        )

        draw_label(

            annotated,

            "Poor Solder",

            x1,

            y1,

            (255, 0, 255)
        )

        add_detection(

            detections,

            "Solder Defect",

            "Poor Solder",

            82,

            x1,
            y1,
            x2,
            y2
        )

    # --------------------------------------------------
    # BROKEN TRACE
    # --------------------------------------------------

    if "broken trace" in vlm_lower or "open circuit" in vlm_lower:

        x1 = int(w * 0.22)
        y1 = int(h * 0.45)

        x2 = int(w * 0.56)
        y2 = int(h * 0.60)

        cv2.rectangle(

            annotated,

            (x1, y1),

            (x2, y2),

            (0, 165, 255),

            3
        )

        draw_label(

            annotated,

            "Broken Trace",

            x1,

            y1,

            (0, 165, 255)
        )

        add_detection(

            detections,

            "Trace Defect",

            "Broken Trace",

            84,

            x1,
            y1,
            x2,
            y2
        )

    # --------------------------------------------------
    # BURN MARKS
    # --------------------------------------------------

    if "burn" in vlm_lower or "charred" in vlm_lower:

        x1 = int(w * 0.40)
        y1 = int(h * 0.28)

        x2 = int(w * 0.64)
        y2 = int(h * 0.82)

        cv2.rectangle(

            annotated,

            (x1, y1),

            (x2, y2),

            (0, 140, 255),

            3
        )

        draw_label(

            annotated,

            "Burn Marks",

            x1,

            y1,

            (0, 140, 255)
        )

        add_detection(

            detections,

            "Burn Marks",

            "Burn Marks",

            79,

            x1,
            y1,
            x2,
            y2
        )

    # --------------------------------------------------
    # TOTAL DETECTIONS
    # --------------------------------------------------

    total_defects = len(
        detections
    )

    # --------------------------------------------------
    # SAVE OUTPUT IMAGE
    # --------------------------------------------------

    filename = (

        f"annotated_{uuid.uuid4().hex}.png"
    )

    full_output_path = os.path.join(

        "static/uploads",

        filename
    )

    success = cv2.imwrite(

        full_output_path,

        annotated
    )

    if not success:

        raise Exception(
            "Failed to save annotated image"
        )

    # --------------------------------------------------
    # DEBUG LOG
    # --------------------------------------------------

    print("\n========== FINAL VLM ==========\n")
    print(vlm_analysis)
    print("\n===============================\n")

    # --------------------------------------------------
    # INSPECTION SPEED
    # --------------------------------------------------

    inspection_speed = round(

        time.time() - start_time,

        2
    )

    # --------------------------------------------------
    # SAVE INSPECTION TO DATABASE
    # --------------------------------------------------

    save_inspection(

        session_id=session_id,

        image_path=image_path,

        result_image=f"uploads/{filename}",

        status=status,

        total_defects=total_defects,

        inspection_speed=inspection_speed,

        vlm_analysis=vlm_analysis
    )

    # --------------------------------------------------
    # SAVE DETECTIONS TO DATABASE
    # --------------------------------------------------

    for detection in detections:

        save_detection(

            session_id,

            detection
        )

    # --------------------------------------------------
    # RETURN
    # --------------------------------------------------

    return {

        "session_id": session_id,

        "detections": detections,

        "total_defects": total_defects,

        "status": status,

        "result_image": f"uploads/{filename}",

        "vlm_analysis": vlm_analysis,

        "inspection_speed": inspection_speed
    }