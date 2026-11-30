# RecallIQ

RecallIQ is a local study app that turns class notes into AI-generated revision cards and quizzes. It stores study materials and results in SQLite and uses Streamlit for its interface.

## Run the app on Windows

1. Install Python 3.10 or newer.
2. Open PowerShell in this folder and create an environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your Gemini API key to `GEMINI_API_KEY`.
4. Start RecallIQ:

   ```powershell
   streamlit run app.py
   ```

The app creates `data/recalliq.db` the first time it runs. Keep `.env` private; it contains your API key. Gemini access, model names, and quotas can change, so check your account before a live demo.

## Project map

- `app.py` — pages, forms, charts, and the user workflow.
- `document_processor.py` — local extraction from PDF, PPTX, DOCX, and TXT files.
- `ai_service.py` — Gemini requests and response validation.
- `database.py` — SQLite tables and data operations.
- `analytics.py` — accuracy calculations and topic labels.
- `data/` — local database location; database files are not part of this source package.
- `PROJECT_GUIDE.md` — architecture, learning notes, and a four-person presentation plan.

## Important limitations

- RecallIQ is a local, single-user prototype without login or multi-user data separation.
- Scanned PDF OCR is not included.
- Short-answer and fill-in-the-blank results use normalized exact text matching, not semantic grading.
- Model-generated answers and source references can be wrong; check them against your notes.
