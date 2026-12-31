# Smart Resume Analyzer with AI-Based Feedback

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Render-46E3B7?style=for-the-badge&logo=render&logoColor=000)](https://resume-analyzer-3xik.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.14.3-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![NLP](https://img.shields.io/badge/NLP-spaCy%20%7C%20NLTK%20%7C%20TF--IDF-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)

An industry-oriented **Python Flask** web application that parses resumes (`PDF`, `DOCX`, `TXT`, or pasted text), evaluates structural quality on a transparent **100-point rubric**, measures **ATS keyword compatibility** using classical NLP (`spaCy`, `NLTK`, and `scikit-learn` TF-IDF cosine similarity), generates prioritized improvement suggestions, and stores report history in **SQLite**.

Designed as a clean, deterministic, and reproducible AI/NLP engineering project—delivering explainable diagnostics without deep learning or external LLM API overhead.

> **Live Demo:** [resume-analyzer-3xik.onrender.com](https://resume-analyzer-3xik.onrender.com)  
> *Hosted on Render's free tier; the first load after 15 minutes of inactivity may take ~50–60 seconds to wake up.*

---

## Architecture Pipeline

```text
Resume Input (PDF / DOCX / TXT / Raw Text) + Target Role or Custom JD
        │
        ▼
[ Module 1: analyzer/parser.py ]       → Text extraction, contact metadata & section detection
        │
        ├──▶ [ Module 2: analyzer/scorer.py ]       → Deterministic 100-point rubric scoring
        │
        ├──▶ [ Module 3: analyzer/nlp_matcher.py ]  → Synonym match, tokenization & TF-IDF similarity
        │
        ▼
[ Module 4: analyzer/feedback.py ]     → Prioritized (High / Medium / Low) action items
        │
        ▼
[ Orchestrator: analyzer/pipeline.py ] → Combines outputs → SQLite (database.py) & Dashboard UI
```

---

## Key Modules

1. **Module 1 — Resume Upload & Parsing (`analyzer/parser.py`)**
   - Extracts text from `.pdf` (`pypdf`), `.docx` (`python-docx`), `.txt`, or pasted raw text.
   - Detects contact metadata (email, phone, GitHub, LinkedIn, portfolio URLs) and standard resume sections.

2. **Module 2 — Resume Score Analyzer (`analyzer/scorer.py`)**
   - Evaluates resumes against an explainable **100-point rubric**:

   | Evaluation Parameter | Max Points |
   | :--- | :---: |
   | Resume Structure | 20 |
   | Skills Section | 20 |
   | Projects Section | 20 |
   | Education Details | 15 |
   | Resume Completeness & Impact | 15 |
   | Contact Information | 10 |
   | **Total** | **100** |

3. **Module 3 — ATS Keyword Checker (`analyzer/nlp_matcher.py`)**
   - Includes 5 built-in target role profiles (`data/roles.json`): **AI / ML Engineer**, **Data Analyst**, **Web Developer**, **Cloud Engineer**, and **AI Research / Safety Intern**.
   - Supports pasting any **custom Job Description** for tailored matching.
   - Combines skill synonym matching, `spaCy`/`NLTK` tokenization (with automatic offline fallback), and `scikit-learn` TF-IDF cosine similarity.

4. **Module 4 — Smart Feedback System (`analyzer/feedback.py`)**
   - Produces prioritized recommendations (**High**, **Medium**, **Low**) covering formatting, contact links, quantified impact, certifications, and missing role keywords.

5. **Module 5 — Dashboard & Report Generation (`templates/dashboard.html`)**
   - Dark-themed UI built with Tailwind CSS and interactive Chart.js visualizations.
   - Includes SQLite report history (`/history`), printable PDF export (`Print / Save PDF`), and structured JSON report download.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.14.3, Flask, Gunicorn |
| **Document Parsing** | `pypdf`, `python-docx` |
| **NLP & Matching** | `scikit-learn` (TF-IDF & Cosine Similarity), `spaCy` (`en_core_web_sm`), `NLTK` |
| **Frontend** | Jinja2 Templates, Tailwind CSS, Chart.js, Vanilla JavaScript |
| **Database** | SQLite |
| **Testing & Hosting** | Python `unittest`, Render (`render.yaml` Blueprint & `Procfile`) |

---

## Project Structure

```text
smart_resume_analyzer/
├── app.py                   # Flask server, web views & /api/health endpoint
├── database.py              # SQLite persistence layer
├── requirements.txt         # Python dependencies
├── Procfile                 # Gunicorn entrypoint (Render)
├── render.yaml              # Render deployment blueprint
├── data/
│   └── roles.json           # Target role skill profiles
├── analyzer/
│   ├── parser.py            # Module 1: Text, contact & section extraction
│   ├── scorer.py            # Module 2: 100-pt rule-based scoring
│   ├── nlp_matcher.py       # Module 3: ATS keyword & TF-IDF matcher
│   ├── feedback.py          # Module 4: Smart suggestions generator
│   └── pipeline.py          # Orchestrates Modules 1–4
├── templates/               # Jinja2 HTML views (Tailwind + Chart.js)
├── static/                  # Custom CSS & drag-and-drop JS
├── docs/                    # Synthetic sample resumes for testing/demo
└── tests/
    └── test_analyzer.py     # Automated unittest suite
```

---

## Local Setup (Windows / macOS / Linux)

**Recommended Python version:** `3.14.3` (matching `render.yaml`).

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv

   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1

   # macOS / Linux
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Download spaCy English model & NLTK stopwords:**
   ```bash
   python -m spacy download en_core_web_sm
   python -c "import nltk; nltk.download('stopwords')"
   ```

4. **Start the web app:**
   ```bash
   python app.py
   ```
   Open **`http://127.0.0.1:5000`** in your browser. Sample resumes for quick testing are available in the `docs/` folder.

> **Offline Fallback:** Even without downloading `en_core_web_sm` or NLTK stopwords, the analyzer automatically falls back to its built-in tokenizer, stopwords list, and TF-IDF matcher so it runs cleanly out of the box.

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

---

## Deploying to Render

### Option 1: Blueprint Deploy (Recommended)

1. Push this repository to GitHub.
2. In [Render](https://render.com), click **New +** → **Blueprint** and connect the repository.
3. Render automatically reads `render.yaml`, sets Python `3.14.3`, configures the `/api/health` check, and generates `SECRET_KEY`.
4. Click **Apply** to deploy.

### Option 2: Manual Web Service

1. Click **New +** → **Web Service** and connect the repository.
2. Add the following **Environment Variables**:
   - `SECRET_KEY`: any long random string
   - `PYTHON_VERSION`: `3.14.3`
3. Configure the build and start commands:
   - **Build Command:**
     ```bash
     pip install -r requirements.txt && python -m spacy download en_core_web_sm && python -c "import os, nltk; p = os.path.join(os.getcwd(), 'nltk_data'); os.makedirs(p, exist_ok=True); nltk.download('stopwords', download_dir=p)"
     ```
   - **Start Command:**
     ```bash
     NLTK_DATA="$PWD/nltk_data" gunicorn app:app --workers 1 --threads 2 --timeout 120
     ```
4. Click **Deploy**.

> **Low-Memory Plan Note:** The commands above install `en_core_web_sm` and NLTK stopwords so Render matches local NLP behavior. If a free or low-memory instance encounters out-of-memory errors, remove the spaCy/NLTK download steps and the `NLTK_DATA="$PWD/nltk_data"` prefix to run using the lightweight built-in fallback matcher.

---

## Design Decisions & Scope Limitations

- **Explainable Classical NLP:** Intentionally prioritizes transparent rule-based scoring and TF-IDF keyword matching over black-box LLM prompts for deterministic, auditable feedback.
- **Text-Based Documents Only:** Scanned image-only PDFs are not OCR-processed; upload text-selectable `.pdf`, `.docx`, or `.txt` files.
- **Single-User Prototype Storage:** Uses local SQLite without user authentication, tailored for lightweight demo and evaluation workflows.
- **Ephemeral Cloud Storage:** Default Render container disks reset on redeploys or restarts, clearing `resume_analyzer.db` unless a persistent disk is attached and `DATABASE_PATH` points inside the mounted volume.

---

## Author

**Ayush Paul** — [GitHub](https://github.com/ayushpaul74396-art)
