# --------------------------------------------------
# COMPONENT DETECTOR
# TEMPORARILY DISABLED
# FOR PERFORMANCE OPTIMIZATION
# --------------------------------------------------

"""
WHY DISABLED?

Your previous setup used:

    YOLOv8n generic COCO detector

That model is NOT trained for:
- PCB capacitors
- PCB resistors
- IC chips
- solder pads
- industrial PCB components

It was causing:
- unnecessary GPU usage
- higher latency
- redundant inference
- browser lag
- slower MiniCPM reasoning

Until a REAL PCB component dataset is trained,
component detection is disabled for performance.
"""


# --------------------------------------------------
# COMPONENT DETECTION FUNCTION
# --------------------------------------------------

def detect_components(

    image_path,

    conf=0.50,

    iou=0.30
):

    # ----------------------------------------------
    # RETURN EMPTY DETECTIONS
    # ----------------------------------------------

    return []