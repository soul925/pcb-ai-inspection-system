def evaluate_inspection(detections):

    severity = "PASS"

    recommendations = []

    summary = ""

    total_defects = len(
        detections
    )

    defect_types = []

    component_counts = {}

    corrosion_detected = False

    critical_detected = False

    # ---------------------------------------------------
    # EXPECTED COMPONENTS
    # ---------------------------------------------------

    expected_components = {

        "IC": 1,
        "Processor": 1,
        "Capacitor": 2,
        "Resistor": 2
    }

    # ---------------------------------------------------
    # NO DEFECTS
    # ---------------------------------------------------

    if total_defects == 0:

        summary = (
            "PCB passed inspection with no defects detected."
        )

        recommendations.append(
            "No action required."
        )

        return {

            "severity": severity,

            "recommendations": recommendations,

            "summary": summary,

            "missing_components": [],

            "component_counts": {}
        }

    # ---------------------------------------------------
    # CRITICAL DEFECTS
    # ---------------------------------------------------

    critical_defects = [

        "Open Circuit",

        "Short",

        "Missing Hole",

        "Mouse Bite",

        "Spur"
    ]

    # ---------------------------------------------------
    # PROCESS DETECTIONS
    # ---------------------------------------------------

    for detection in detections:

        defect_name = detection["class"]

        detection_type = detection["type"]

        defect_types.append(
            defect_name
        )

        # PCB DEFECTS

        if defect_name in critical_defects:

            critical_detected = True

        # CORROSION

        if "corrosion" in defect_name.lower():

            corrosion_detected = True

        # COMPONENTS

        if detection_type == "Component":

            if defect_name not in component_counts:

                component_counts[
                    defect_name
                ] = 0

            component_counts[
                defect_name
            ] += 1

    # ---------------------------------------------------
    # MISSING COMPONENTS
    # ---------------------------------------------------

    missing_components = []

    for component, expected_count in expected_components.items():

        detected_count = component_counts.get(
            component,
            0
        )

        if detected_count < expected_count:

            missing_components.append(
                component
            )

    # ---------------------------------------------------
    # SEVERITY LOGIC
    # ---------------------------------------------------

    if critical_detected:

        severity = "CRITICAL"

    elif corrosion_detected:

        severity = "FAIL"

    elif total_defects > 0:

        severity = "FAIL"

    # ---------------------------------------------------
    # REMOVE DUPLICATES
    # ---------------------------------------------------

    defect_types = list(
        set(defect_types)
    )

    # ---------------------------------------------------
    # SUMMARY
    # ---------------------------------------------------

    summary = (

        f"Inspection completed. "

        f"Detected issues: "

        f"{', '.join(defect_types)}."
    )

    if len(missing_components) > 0:

        summary += (

            f" Missing components: "

            f"{', '.join(missing_components)}."
        )

    # ---------------------------------------------------
    # RECOMMENDATIONS
    # ---------------------------------------------------

    recommendations.append(
        "Manual inspection recommended."
    )

    if critical_detected:

        recommendations.append(
            "Critical PCB failure detected."
        )

    if corrosion_detected:

        recommendations.append(
            "Surface corrosion cleaning required."
        )

    if len(missing_components) > 0:

        recommendations.append(
            "Missing components require assembly repair."
        )

    if total_defects > 5:

        recommendations.append(
            "High defect density detected."
        )

    # ---------------------------------------------------
    # FINAL RETURN
    # ---------------------------------------------------

    return {

        "severity": severity,

        "recommendations": recommendations,

        "summary": summary,

        "missing_components": missing_components,

        "component_counts": component_counts
    }