# Implementation notes

- **Parsing:** `pdfplumber` for PDF text, `python-docx` for DOCX. Contact fields use regex heuristics; names from early non-numeric lines.
- **Embeddings:** `sentence-transformers` with `all-MiniLM-L6-v2` for resume–JD similarity and skill–JD alignment.
- **Skills:** Substring match against `data/skills_taxonomy.json` (extend freely).
- **Scoring:** Weighted sum of six 0–100 subscores; weights normalized to sum to 1 internally.
- **Quality predictor:** Optional Ridge regression on simple length/count features when ≥5 resumes are scored (pseudo-labels).
