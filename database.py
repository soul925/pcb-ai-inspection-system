import sqlite3
import uuid
import os


# --------------------------------------------------
# CONNECT DATABASE
# --------------------------------------------------

conn = sqlite3.connect(

    "pcb_inspections.db",

    check_same_thread=False
)

cursor = conn.cursor()


# --------------------------------------------------
# CREATE INSPECTIONS TABLE
# --------------------------------------------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS inspections (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_id TEXT UNIQUE,

    image_path TEXT,

    result_image TEXT,

    status TEXT,

    total_defects INTEGER,

    inspection_speed REAL,

    vlm_analysis TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

""")

# --------------------------------------------------
# CREATE DETECTIONS TABLE
# --------------------------------------------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS detections (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_id TEXT,

    defect_type TEXT,

    defect_class TEXT,

    confidence REAL,

    x1 INTEGER,
    y1 INTEGER,
    x2 INTEGER,
    y2 INTEGER
)

""")

# --------------------------------------------------
# CREATE FEEDBACK TABLE
# --------------------------------------------------

cursor.execute("""

CREATE TABLE IF NOT EXISTS feedback (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_id TEXT,

    image_path TEXT,

    ai_prediction TEXT,

    corrected_label TEXT,

    approved INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

""")

conn.commit()


# --------------------------------------------------
# CREATE SESSION
# --------------------------------------------------

def create_session():

    return str(uuid.uuid4())


# --------------------------------------------------
# SAVE INSPECTION
# --------------------------------------------------

def save_inspection(

    session_id,

    image_path,

    result_image,

    status,

    total_defects,

    inspection_speed,

    vlm_analysis
):

    cursor.execute("""

    INSERT INTO inspections (

        session_id,

        image_path,

        result_image,

        status,

        total_defects,

        inspection_speed,

        vlm_analysis

    )

    VALUES (?, ?, ?, ?, ?, ?, ?)

    """, (

        session_id,

        image_path,

        result_image,

        status,

        total_defects,

        inspection_speed,

        vlm_analysis
    ))

    conn.commit()


# --------------------------------------------------
# SAVE DETECTION
# --------------------------------------------------

def save_detection(

    session_id,

    detection
):

    cursor.execute("""

    INSERT INTO detections (

        session_id,

        defect_type,

        defect_class,

        confidence,

        x1,
        y1,
        x2,
        y2

    )

    VALUES (?, ?, ?, ?, ?, ?, ?, ?)

    """, (

        session_id,

        detection["type"],

        detection["class"],

        detection["confidence"],

        detection["x1"],
        detection["y1"],
        detection["x2"],
        detection["y2"]
    ))

    conn.commit()


# --------------------------------------------------
# SAVE FEEDBACK
# --------------------------------------------------

def save_feedback(

    session_id,

    image_path,

    ai_prediction,

    corrected_label,

    approved
):

    cursor.execute("""

    INSERT INTO feedback (

        session_id,

        image_path,

        ai_prediction,

        corrected_label,

        approved

    )

    VALUES (?, ?, ?, ?, ?)

    """, (

        session_id,

        image_path,

        ai_prediction,

        corrected_label,

        approved
    ))

    conn.commit()


# --------------------------------------------------
# GET ALL INSPECTIONS
# --------------------------------------------------

def get_all_inspections():

    cursor.execute("""

    SELECT *

    FROM inspections

    ORDER BY id DESC

    """)

    return cursor.fetchall()


# --------------------------------------------------
# GET SINGLE SESSION
# --------------------------------------------------

def get_inspection_by_session(

    session_id
):

    cursor.execute("""

    SELECT *

    FROM inspections

    WHERE session_id = ?

    """, (

        session_id,
    ))

    return cursor.fetchone()


# --------------------------------------------------
# GET SESSION DETECTIONS
# --------------------------------------------------

def get_session_detections(

    session_id
):

    cursor.execute("""

    SELECT *

    FROM detections

    WHERE session_id = ?

    """, (

        session_id,
    ))

    return cursor.fetchall()


# --------------------------------------------------
# GET ALL DETECTIONS
# --------------------------------------------------

def get_all_detections():

    cursor.execute("""

    SELECT *

    FROM detections

    ORDER BY id DESC

    """)

    return cursor.fetchall()


# --------------------------------------------------
# GET DEFECT COUNTS
# --------------------------------------------------

def get_defect_counts():

    cursor.execute("""

    SELECT defect_class, COUNT(*)

    FROM detections

    GROUP BY defect_class

    ORDER BY COUNT(*) DESC

    """)

    return cursor.fetchall()


# --------------------------------------------------
# GET PASS FAIL COUNTS
# --------------------------------------------------

def get_pass_fail_counts():

    cursor.execute("""

    SELECT status, COUNT(*)

    FROM inspections

    GROUP BY status

    """)

    return cursor.fetchall()


# --------------------------------------------------
# GET DAILY INSPECTIONS
# --------------------------------------------------

def get_daily_inspections():

    cursor.execute("""

    SELECT DATE(created_at), COUNT(*)

    FROM inspections

    GROUP BY DATE(created_at)

    ORDER BY DATE(created_at)

    """)

    return cursor.fetchall()


# --------------------------------------------------
# GET DEFECT TREND OVER TIME
# --------------------------------------------------

def get_defect_trends():

    cursor.execute("""

    SELECT
        DATE(inspections.created_at),
        detections.defect_class,
        COUNT(*)

    FROM detections

    INNER JOIN inspections

    ON detections.session_id = inspections.session_id

    GROUP BY
        DATE(inspections.created_at),
        detections.defect_class

    ORDER BY
        DATE(inspections.created_at)

    """)

    return cursor.fetchall()


# --------------------------------------------------
# DELETE SESSION
# --------------------------------------------------

def delete_session(

    session_id
):

    # --------------------------------------------------
    # GET FILES
    # --------------------------------------------------

    cursor.execute("""

    SELECT image_path, result_image

    FROM inspections

    WHERE session_id = ?

    """, (

        session_id,
    ))

    row = cursor.fetchone()

    if row:

        image_path = row[0]
        result_image = row[1]

        try:

            if image_path and os.path.exists(image_path):

                os.remove(image_path)

        except:
            pass

        try:

            if result_image:

                result_full_path = os.path.join(

                    "static",

                    result_image
                )

                if os.path.exists(result_full_path):

                    os.remove(result_full_path)

        except:
            pass

    # --------------------------------------------------
    # DELETE DETECTIONS
    # --------------------------------------------------

    cursor.execute("""

    DELETE FROM detections

    WHERE session_id = ?

    """, (

        session_id,
    ))

    # --------------------------------------------------
    # DELETE FEEDBACK
    # --------------------------------------------------

    cursor.execute("""

    DELETE FROM feedback

    WHERE session_id = ?

    """, (

        session_id,
    ))

    # --------------------------------------------------
    # DELETE INSPECTION
    # --------------------------------------------------

    cursor.execute("""

    DELETE FROM inspections

    WHERE session_id = ?

    """, (

        session_id,
    ))

    conn.commit()