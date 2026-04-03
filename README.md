# Resume Intelligence Dashboard

AI-powered multi-resume ranking with Streamlit, sentence embeddings, and explainable scoring.

## Quick Start

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

## Project layout

```
resumeanalyze/
├── app.py                 # Streamlit UI
├── core/                  # Parser, models, features, scoring
├── data/
│   ├── skills_taxonomy.json
│   └── sample_resumes/    # Optional test PDFs/DOCX
├── outputs/cache/         # Optional local caches
├── client/                # React download page (optional)
└── requirements.txt
```

## Frontend (download page)

```bash
cd client
npm install
npm run dev
```

## Scoring

Six weighted components: JD relevance, skill match, experience fit, English/length signals, impact metrics, and structure/design heuristics. Adjust weights in the sidebar.

## Notes

- First run downloads the `all-MiniLM-L6-v2` embedding model (~80MB).
- PDFs must be text-based (not scanned images) for best results.
