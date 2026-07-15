import os
import json
import re
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

ANALYSIS_PROMPT = """You are an expert technical recruiter and resume coach.
Compare the RESUME against the JOB DESCRIPTION below and return ONLY a
single valid JSON object (no markdown fences, no commentary) with exactly
this shape:

{{
  "match_score": <integer 0-100>,
  "summary": "<2-3 sentence honest overall assessment>",
  "matched_keywords": ["<keyword or skill found in both>", ...],
  "missing_keywords": ["<important keyword/skill in the JD but absent or weak in the resume>", ...],
  "strengths": ["<specific strength, tied to actual resume content>", ...],
  "gaps": [
    {{
      "issue": "<specific gap or weakness>",
      "suggestion": "<concrete, actionable fix — reword this bullet, add this metric, etc.>"
    }}
  ]
}}

Rules:
- Base match_score on real overlap between required skills/experience in the JD and what's evidenced in the resume. Do not default to a comfortable middle number.
- matched_keywords and missing_keywords should be actual terms/phrases, ATS-style (e.g. "SQL", "stakeholder management", "React"), not vague categories.
- Every gap needs a concrete, specific suggestion — never generic advice like "add more detail".
- 5-10 items each for matched_keywords, missing_keywords, and gaps where the content supports it.
- Be honest and specific, not encouraging for its own sake.

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}
"""


def extract_json(text: str) -> dict:
    """Pull a JSON object out of the model's text response, tolerating
    accidental markdown fences or leading/trailing chatter."""
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text.strip())
    text = re.sub(r"```$", "", text.strip())
    text = text.strip()
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in model response")
    return json.loads(match.group(0))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True) or {}
    job_description = (data.get("job_description") or "").strip()
    resume_text = (data.get("resume_text") or "").strip()

    if not job_description or not resume_text:
        return jsonify({"error": "Both job description and resume text are required."}), 400

    if not GROQ_API_KEY:
        return jsonify({
            "error": "GROQ_API_KEY is not set on the server. Add it to your .env file."
        }), 500

    prompt = ANALYSIS_PROMPT.format(
        job_description=job_description,
        resume_text=resume_text,
    )

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"}  # Forces Groq to output JSON compliant text
    }

    try:
        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        
        payload_data = response.json()
        raw_text = payload_data["choices"][0]["message"]["content"]
        result = extract_json(raw_text)
        
    except requests.exceptions.RequestException as exc:
        return jsonify({"error": f"Groq API request failed: {exc}"}), 502
    except (KeyError, IndexError, ValueError, json.JSONDecodeError) as exc:
        return jsonify({"error": f"Could not parse Groq response: {exc}"}), 502

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)