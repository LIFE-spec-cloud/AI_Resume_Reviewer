# Redline — AI Resume Reviewer

Paste a job description and your resume text. Redline sends both to the
GROQ API and marks your resume up the way a recruiter would: a match
score, the keywords that landed, the ones that are missing, and specific
line-by-line suggestions — not generic "add more detail" advice.

Built for **FORGETRACK 2026 · Tech Track · Final Project** (SAE DTU).

## What it does

1. You paste a job description and your resume text (plain text, no
   need to format anything).
2. The Flask backend builds a structured prompt and calls the Gemini API,
   asking for a strict JSON response.
3. The frontend renders that response as an "editor's markup": a
   circular stamp with your match score, chips for matched vs. missing
   keywords, and numbered margin notes — each with a specific,
   actionable fix.

## Tech stack

- **Backend:** Python, Flask
- **AI:** GROQ API (`llama-3.3-70b-versatile` by default)
- **Frontend:** Vanilla HTML/CSS/JS (no framework, no build step)
- **Fonts:** Fraunces (display), Inter (body), IBM Plex Mono (data/labels)

## Running it locally

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd ai-resume-reviewer

# 2. Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your Gemini API key
cp .env.example .env
# then edit .env and paste your key from https://aistudio.google.com/app/apikey

# 5. Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Deploying

Deploy for free on [Railway](https://docs.railway.app/guides/flask) or
[Render](https://render.com) — connect the GitHub repo, add the
`GROQ_API_KEY` environment variable in the platform's dashboard, and
it will pick up `requirements.txt` and `app.py` automatically.

## Project structure

```
ai-resume-reviewer/
├── app.py                  # Flask app + Gemini API call + JSON parsing
├── requirements.txt
├── .env.example
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Screenshots

![Job Description and Resume Input Screen](Screenshots/Image_1.png)
![Match score, keyword chips, and margin notes](Screenshots/Image_2.png)
![Match score, keyword chips, and margin notes](Screenshots/Image_3.png)

## Reflection

**What was the hardest part of building this?**
—The most challenging part was ensuring the LLM reliably returned a perfectly structured JSON payload without accidental conversational text or broken formatting. Initially, network connection errors and shifting the app logic from the Gemini API schema to the Groq ChatCompletion structure required careful debugging of request payloads, authentication headers, and text-parsing regular expressions to prevent the web app from crashing on bad API responses.

**What would you improve with more time?**
—With more time, I would replace the simple text-area inputs with a robust file-upload component using a Python library like PyMuPDF or python-docx so users could directly upload actual PDF or DOCX resume files. Additionally, I would implement an asynchronous loading spinner on the frontend to improve the user experience while the backend waits for the API network request to complete.

**What skill from this program do you now feel genuinely confident in?**
—I now feel genuinely confident in developing backend routing with Flask and integrating external generative AI APIs into a working web application. Learning how to securely handle credentials using environment variables, manage API errors gracefully, and structure system prompts to force clean JSON outputs has given me a practical foundation in building functional software.
