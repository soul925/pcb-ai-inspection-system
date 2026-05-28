from flask import (

    Flask,

    render_template,

    request,

    send_file,

    redirect,

    url_for
)

from werkzeug.utils import secure_filename

from services.inspection_service import run_full_inspection
from services.report_service import generate_pdf_report

from rules.inspection_rules import evaluate_inspection

from database import (

    get_all_inspections,

    get_all_detections,

    get_defect_counts,

    get_pass_fail_counts,

    get_daily_inspections,

    get_defect_trends,

    delete_session,

    get_inspection_by_session,

    get_session_detections,

    save_feedback
)

import os
import uuid
import threading
import requests

from datetime import datetime


# --------------------------------------------------
# FLASK APP
# --------------------------------------------------

app = Flask(__name__)


# --------------------------------------------------
# CONFIG
# --------------------------------------------------

UPLOAD_FOLDER = os.path.join(

    "static",

    "uploads"
)

os.makedirs(

    UPLOAD_FOLDER,

    exist_ok=True
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# --------------------------------------------------
# ALLOWED FILE TYPES
# --------------------------------------------------

ALLOWED_EXTENSIONS = {

    "png",

    "jpg",

    "jpeg"
}


# --------------------------------------------------
# PRELOAD MINICPM-V
# --------------------------------------------------

def preload_vlm():

    try:

        print("\n===================================")
        print("Preloading MiniCPM-V...")
        print("===================================\n")

        response = requests.post(

            "http://127.0.0.1:11434/api/generate",

            json={

                "model": "minicpm-v",

                "prompt": "hello",

                "stream": False
            },

            timeout=120
        )

        if response.status_code == 200:

            print("\n===================================")
            print("MiniCPM-V preloaded successfully.")
            print("===================================\n")

        else:

            print(

                "\nMiniCPM preload failed:",

                response.text
            )

    except Exception as e:

        print(

            "\nMiniCPM preload failed:",

            str(e)
        )


# --------------------------------------------------
# START BACKGROUND PRELOAD
# --------------------------------------------------

threading.Thread(

    target=preload_vlm,

    daemon=True

).start()


# --------------------------------------------------
# VALIDATE FILE
# --------------------------------------------------

def allowed_file(filename):

    return (

        "." in filename

        and

        filename.rsplit(

            ".",

            1

        )[1].lower()

        in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# HOME ROUTE
# --------------------------------------------------

@app.route(

    "/",

    methods=["GET", "POST"]
)

def index():

    result_image = None

    uploaded_image = None

    detections = []

    total_defects = 0

    component_count = 0

    status = "PASS"

    severity = "PASS"

    recommendations = []

    inspection_time = None

    inspection_speed = None

    error = None

    component_counts = {}

    vlm_analysis = ""

    session_id = None

    if request.method == "POST":

        file = request.files.get("file")

        # --------------------------------------------------
        # VALIDATE FILE
        # --------------------------------------------------

        if not file or file.filename == "":

            error = "No file selected"

            return render_template(

                "index.html",

                error=error
            )

        if not allowed_file(file.filename):

            error = "Unsupported file format"

            return render_template(

                "index.html",

                error=error
            )

        # --------------------------------------------------
        # UNIQUE FILENAMES
        # --------------------------------------------------

        original_filename = secure_filename(

            file.filename
        )

        unique_id = str(

            uuid.uuid4()

        )[:8]

        input_filename = (

            f"{unique_id}_{original_filename}"
        )

        # --------------------------------------------------
        # SAVE IMAGE
        # --------------------------------------------------

        upload_path = os.path.join(

            app.config["UPLOAD_FOLDER"],

            input_filename
        )

        file.save(upload_path)

        uploaded_image = (

            f"uploads/{input_filename}"
        )

        # --------------------------------------------------
        # RUN INSPECTION
        # --------------------------------------------------

        inspection_results = run_full_inspection(

            upload_path
        )

        # --------------------------------------------------
        # EXTRACT RESULTS
        # --------------------------------------------------

        session_id = inspection_results.get(

            "session_id"
        )

        detections = inspection_results.get(

            "detections",

            []
        )

        total_defects = inspection_results.get(

            "total_defects",

            0
        )

        status = inspection_results.get(

            "status",

            "PASS"
        )

        result_image = inspection_results.get(

            "result_image"
        )

        vlm_analysis = inspection_results.get(

            "vlm_analysis",

            ""
        )

        inspection_speed = inspection_results.get(

            "inspection_speed",

            0
        )

        # --------------------------------------------------
        # COMPONENT COUNTS
        # --------------------------------------------------

        for detection in detections:

            if detection["type"] == "Component":

                component_name = detection[
                    "class"
                ]

                component_counts[
                    component_name
                ] = component_counts.get(

                    component_name,

                    0
                ) + 1

        component_count = sum(

            component_counts.values()
        )

        # --------------------------------------------------
        # RULE ENGINE
        # --------------------------------------------------

        rule_results = evaluate_inspection(

            detections
        )

        severity = rule_results.get(

            "severity",

            "PASS"
        )

        recommendations = rule_results.get(

            "recommendations",

            []
        )

        # --------------------------------------------------
        # AUTO FAIL IF CORROSION
        # --------------------------------------------------

        if "corrosion" in vlm_analysis.lower():

            severity = "CRITICAL"

            status = "FAIL"

        # --------------------------------------------------
        # INSPECTION TIME
        # --------------------------------------------------

        inspection_time = datetime.now().strftime(

            "%Y-%m-%d %H:%M:%S"
        )

    return render_template(

        "index.html",

        uploaded_image=uploaded_image,

        result_image=result_image,

        detections=detections,

        total_defects=total_defects,

        component_count=component_count,

        status=status,

        severity=severity,

        recommendations=recommendations,

        inspection_time=inspection_time,

        inspection_speed=inspection_speed,

        error=error,

        component_counts=component_counts,

        vlm_analysis=vlm_analysis,

        session_id=session_id
    )


# --------------------------------------------------
# DOWNLOAD REPORT
# --------------------------------------------------

@app.route(

    "/download-report/<session_id>"
)

def download_report(

    session_id
):

    inspections = get_all_inspections()

    inspection = None

    for row in inspections:

        if row[1] == session_id:

            inspection = {

                "session_id": row[1],
                "image_path": row[2],
                "result_image": row[3],
                "status": row[4],
                "total_defects": row[5],
                "inspection_speed": row[6],
                "vlm_analysis": row[7]
            }

            break

    if inspection is None:

        return "Report not found"

    pdf_path = generate_pdf_report(

        inspection
    )

    return send_file(

        pdf_path,

        as_attachment=True
    )


# --------------------------------------------------
# HISTORY PAGE
# --------------------------------------------------

@app.route("/history")

def history():

    inspections = get_all_inspections()

    return render_template(

        "history.html",

        inspections=inspections
    )


# --------------------------------------------------
# DELETE SESSION
# --------------------------------------------------

@app.route("/delete/<session_id>")

def delete_inspection(session_id):

    delete_session(session_id)

    return redirect(url_for("history"))


# --------------------------------------------------
# ANALYTICS DASHBOARD
# --------------------------------------------------

@app.route("/analytics")

def analytics():

    # --------------------------------------------------
    # DATABASE QUERIES
    # --------------------------------------------------

    defect_counts_raw = get_defect_counts()

    pass_fail_raw = get_pass_fail_counts()

    daily_raw = get_daily_inspections()

    trend_raw = get_defect_trends()

    # --------------------------------------------------
    # DEFECT COUNTS
    # --------------------------------------------------

    defect_labels = []
    defect_values = []

    for row in defect_counts_raw:

        defect_labels.append(row[0])
        defect_values.append(row[1])

    # --------------------------------------------------
    # PASS FAIL
    # --------------------------------------------------

    pass_count = 0
    fail_count = 0

    for row in pass_fail_raw:

        if row[0] == "PASS":

            pass_count = row[1]

        elif row[0] == "FAIL":

            fail_count = row[1]

    # --------------------------------------------------
    # DAILY INSPECTIONS
    # --------------------------------------------------

    daily_labels = []
    daily_values = []

    for row in daily_raw:

        daily_labels.append(row[0])
        daily_values.append(row[1])

    # --------------------------------------------------
    # DEFECT TRENDS
    # --------------------------------------------------

    trend_data = []

    for row in trend_raw:

        trend_data.append({

            "date": row[0],
            "defect": row[1],
            "count": row[2]
        })

    return render_template(

        "analytics.html",

        defect_labels=defect_labels,

        defect_values=defect_values,

        pass_count=pass_count,

        fail_count=fail_count,

        daily_labels=daily_labels,

        daily_values=daily_values,

        trend_data=trend_data
    )


# --------------------------------------------------
# SAVE FEEDBACK
# --------------------------------------------------

@app.route(

    "/feedback/<session_id>",

    methods=["POST"]
)

def feedback(session_id):

    ai_prediction = request.form.get(

        "ai_prediction"
    )

    corrected_label = request.form.get(

        "corrected_label"
    )

    approved = request.form.get(

        "approved"
    )

    image_path = request.form.get(

        "image_path"
    )

    save_feedback(

        session_id,

        image_path,

        ai_prediction,

        corrected_label,

        approved
    )

    return redirect(url_for("history"))


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=False,

        threaded=True
    )