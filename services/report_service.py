from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image
)

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.lib.pagesizes import letter

import os


# --------------------------------------------------
# GENERATE PDF REPORT
# --------------------------------------------------

def generate_pdf_report(

    inspection
):

    session_id = inspection["session_id"]

    pdf_path = f"static/reports/{session_id}.pdf"

    os.makedirs(

        "static/reports",

        exist_ok=True
    )

    doc = SimpleDocTemplate(

        pdf_path,

        pagesize=letter
    )

    styles = getSampleStyleSheet()

    elements = []

    # --------------------------------------------------
    # TITLE
    # --------------------------------------------------

    elements.append(

        Paragraph(

            "PCB AI Inspection Report",

            styles["Title"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    # --------------------------------------------------
    # STATUS
    # --------------------------------------------------

    elements.append(

        Paragraph(

            f"<b>Status:</b> {inspection['status']}",

            styles["BodyText"]
        )
    )

    elements.append(

        Paragraph(

            f"<b>Total Defects:</b> "
            f"{inspection['total_defects']}",

            styles["BodyText"]
        )
    )

    elements.append(

        Paragraph(

            f"<b>Inspection Speed:</b> "
            f"{inspection['inspection_speed']} sec",

            styles["BodyText"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    # --------------------------------------------------
    # ORIGINAL IMAGE
    # --------------------------------------------------

    if os.path.exists(

        inspection["image_path"]
    ):

        elements.append(

            Paragraph(

                "Original PCB",

                styles["Heading2"]
            )
        )

        elements.append(

            Image(

                inspection["image_path"],

                width=250,

                height=200
            )
        )

        elements.append(
            Spacer(1, 20)
        )

    # --------------------------------------------------
    # RESULT IMAGE
    # --------------------------------------------------

    result_path = os.path.join(

        "static",

        inspection["result_image"]
    )

    if os.path.exists(result_path):

        elements.append(

            Paragraph(

                "Annotated Result",

                styles["Heading2"]
            )
        )

        elements.append(

            Image(

                result_path,

                width=250,

                height=200
            )
        )

        elements.append(
            Spacer(1, 20)
        )

    # --------------------------------------------------
    # AI ANALYSIS
    # --------------------------------------------------

    elements.append(

        Paragraph(

            "AI Analysis",

            styles["Heading2"]
        )
    )

    elements.append(

        Paragraph(

            inspection["vlm_analysis"].replace(

                "\n",

                "<br/>"
            ),

            styles["BodyText"]
        )
    )

    # --------------------------------------------------
    # BUILD PDF
    # --------------------------------------------------

    doc.build(elements)

    return pdf_path