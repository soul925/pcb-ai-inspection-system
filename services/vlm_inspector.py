import requests
import base64

from PIL import Image
import tempfile


# --------------------------------------------------
# INDUSTRIAL VLM ANALYSIS
# --------------------------------------------------

def analyze_pcb_with_vlm(

    image_path
):

    # --------------------------------------------------
    # STRICT INDUSTRIAL PROMPT
    # --------------------------------------------------

    prompt = """
You are a strict industrial PCB inspection AI.

Analyze ONLY defects that are CLEARLY and VISIBLY present.

CRITICAL RULES:

1. NEVER hallucinate defects.
2. NEVER assume hidden damage.
3. NEVER invent burn marks, solder defects, oxidation, corrosion, or broken traces.
4. ONLY report defects if visually obvious.
5. If the PCB appears normal, explicitly say:
   "No visible defects detected."
6. Do NOT mark manufacturing patterns, PCB traces,
   lighting variations, shadows, silk printing,
   or reflections as defects.
7. Do NOT guess.
8. Be conservative.
9. False positives are unacceptable.
10. Only report defects with strong visual evidence.

Visible defect types allowed:

- corrosion
- oxidation
- burn mark
- broken trace
- solder bridge
- open circuit
- missing component
- physically damaged region

If image appears clean:
Return exactly:

DEFECT SUMMARY
--------------
- No visible defects detected

SEVERITY
--------
LOW

RECOMMENDED ACTION
------------------
- Inspection completed successfully

Otherwise return:

DEFECT SUMMARY
--------------
- visible defect
- visible defect

SEVERITY
--------
LOW / MEDIUM / HIGH / CRITICAL

RECOMMENDED ACTION
------------------
- action
- action
"""

    try:

        # --------------------------------------------------
        # RESIZE IMAGE
        # --------------------------------------------------

        img = Image.open(image_path)

        img.thumbnail((768, 768))

        temp_path = tempfile.mktemp(

            suffix=".jpg"
        )

        img.save(

            temp_path,

            quality=90
        )

        # --------------------------------------------------
        # READ IMAGE
        # --------------------------------------------------

        with open(

            temp_path,

            "rb"

        ) as image_file:

            image_base64 = base64.b64encode(

                image_file.read()

            ).decode("utf-8")

        # --------------------------------------------------
        # OLLAMA PAYLOAD
        # --------------------------------------------------

        payload = {

            "model": "minicpm-v",

            "prompt": prompt,

            "images": [

                image_base64
            ],

            "stream": False,

            "options": {

                "temperature": 0.05,

                "repeat_penalty": 1.2,

                "top_k": 10,

                "top_p": 0.4,

                "num_predict": 120,

                "num_ctx": 4096,

                "mirostat": 0
            }
        }

        # --------------------------------------------------
        # API REQUEST
        # --------------------------------------------------

        response = requests.post(

            "http://127.0.0.1:11434/api/generate",

            json=payload,

            timeout=120
        )

        if response.status_code != 200:

            return f"Ollama API Error: {response.text}"

        result = response.json()

        output = result.get(

            "response",

            "No VLM response."
        )

        # --------------------------------------------------
        # CLEAN OUTPUT
        # --------------------------------------------------

        output = output.strip()

        lines = [

            line.strip()

            for line in output.splitlines()

            if line.strip()
        ]

        cleaned_output = "\n".join(lines)

        return cleaned_output

    except Exception as e:

        return f"VLM Error: {str(e)}"