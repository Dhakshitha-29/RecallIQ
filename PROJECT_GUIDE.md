# RecallIQ — Project and Presentation Guide

## 1. What the project does

RecallIQ is a study assistant built with Python and Streamlit. A learner adds notes by uploading a PDF, PowerPoint, Word document, or text file, or by pasting text. RecallIQ extracts and stores the text, sends relevant content to Gemini when the learner asks for cards or a quiz, saves generated material and results in SQLite, and shows study progress.

The important design idea is that each file has one main job:

| File | Main responsibility |
| --- | --- |
| `app.py` | Displays the interface and connects the user actions to the other modules. |
| `document_processor.py` | Extracts and cleans text from supported files. |
| `ai_service.py` | Requests cards and questions from Gemini and checks the response. |
| `database.py` | Creates SQLite tables and saves or retrieves app data. |
| `analytics.py` | Calculates accuracy and assigns understandable topic labels. |

## 2. How information moves through the app

1. The learner adds notes in **Study materials**.
2. `document_processor.py` extracts text locally. `database.py` stores the text in the `materials` table.
3. The learner chooses a material in **Flashcards** or **Quiz studio**.
4. `ai_service.py` sends the selected notes and generation settings to Gemini, then checks that the returned JSON has the expected structure.
5. `database.py` saves cards, quizzes, questions, submitted answers, and scores.
6. The dashboard reads stored results. `analytics.py` summarizes accuracy by topic and gives cautious labels when there is enough data.

Uploaded material is source content for Gemini, not an instruction to the app. RecallIQ asks the model to use facts supported by that material. Generated answers still need to be checked by a student.

## 3. Four-person presentation plan

Use four equal presentation slots of about **4–5 minutes each**. Each person explains one stage of the same user journey. The code is kept in its working modules; the sections below divide the explanation into four coherent responsibilities without splitting functions across files.

### Part 1 — Interface and app flow

**Files / areas:** `app.py` setup, navigation, shared helpers, and Dashboard page.

**Explain:**

- Streamlit is the framework used to create the pages and controls in Python.
- `st.set_page_config` sets the browser title and layout; `db.init_db()` prepares storage when the app starts.
- The sidebar radio selects one of the app pages.
- `material_selector()` gives later pages a consistent way to choose saved notes.
- `content_for()` retrieves a material and optionally narrows it to text containing the selected topic.
- The dashboard uses real saved quiz attempts for its metrics and charts; it does not show sample scores when the database is empty.

**Suggested demo:** Open Dashboard with no results, then point out where metrics and charts appear after a quiz attempt.

**Handoff:** “Now that we have seen how the interface routes a learner, Part 2 shows how notes enter the system.”

### Part 2 — Study materials and text extraction

**Files / areas:** Study materials page in `app.py`; all of `document_processor.py`; material functions in `database.py`.

**Explain:**

- The learner can upload PDF, PPTX, DOCX, and TXT, or paste text directly.
- `extract_text()` checks the extension and the 20 MB limit before extracting content.
- PDF pages and PowerPoint slides receive labels so page or slide context can be retained; Word paragraphs and tables are read as text.
- `clean_text()` removes null characters and excess whitespace. `split_into_chunks()` prepares long text for manageable AI requests.
- `db.add_material()` stores the filename, subject, and extracted text; SQLite keeps the data locally in `data/recalliq.db`.

**Suggested demo:** Paste a short set of notes, save them, and show the extracted text preview and saved-material list.

**Handoff:** “The saved notes are ready. Part 3 explains how they become revision cards.”

### Part 3 — Gemini and flashcards

**Files / areas:** `generate_flashcards()` and shared request helpers in `ai_service.py`; Flashcards page in `app.py`; `db.save_flashcards()` in `database.py`.

**Explain:**

- The learner chooses a source, optional topic, card count, and difficulty.
- `generate_flashcards()` builds a prompt that requests concept summaries, key points, memory tips, and source references from the selected notes.
- `_generate_json()` calls the Gemini SDK and parses the model response. `AIServiceError` gives the interface a readable failure to show.
- `generate_flashcards()` checks required fields and filters malformed or duplicate cards before returning them.
- `db.save_flashcards()` stores the title and revision-note details. The page displays cards and lets the learner navigate, shuffle, bookmark, or edit them.

**Suggested demo:** Generate a small set of cards from saved notes, then show a card and its key points.

**Handoff:** “Cards help with revision. Part 4 covers quizzes, saved results, and the progress summaries.”

### Part 4 — Quizzes, storage, and learning analytics

**Files / areas:** `generate_quiz()` in `ai_service.py`; Quiz studio and Mistake Detective pages in `app.py`; quiz and attempt functions in `database.py`; all of `analytics.py`.

**Explain:**

- Quiz generation supports MCQ, true/false, fill-in-the-blank, and short-answer formats.
- The learner’s answers are compared with stored answer keys. Matching normalizes case, spaces, and simple punctuation; it is not semantic grading.
- `save_attempt()` records the score and answer-by-answer correctness in SQLite.
- `dashboard_data()` gathers totals, attempt history, and topic-level counts for the interface.
- `accuracy()` calculates a percentage. `topic_summary()` waits for at least three attempts before labeling a topic, then marks it as “Needs practice,” “Developing,” or “Strong.”
- Mistake Detective shows explanations, suggested revision, and flashcards due for review.

**Suggested demo:** Submit a short quiz, inspect the result explanation, and show how the dashboard or topic summary uses the saved attempt.

**Closing:** “Together, the four stages turn a learner’s notes into study material, then use real quiz results to guide revision.”

## 4. Setup and configuration

1. Install Python 3.10 or newer.
2. In PowerShell, from the project folder, run:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`, then set `GEMINI_API_KEY` to a key from Google AI Studio.
4. Run `streamlit run app.py` and open the local address printed in the terminal.

Do not share `.env` or put a real key in a presentation. The local database is created automatically. The app has no login, and materials are sent to Gemini when generation is requested; only upload material you are allowed to use with that service.

## 5. Learning notes and current limits

- Start reading at `app.py`, then follow its imports into the other files.
- SQL values in `database.py` are passed as parameters rather than inserted into SQL strings.
- Gemini output is JSON-shaped and validated, but AI-generated content can still be inaccurate.
- Scanned PDFs need OCR, which this project does not implement.
- Fill-in-the-blank and short-answer scoring uses normalized exact matching.
- The project is a single-user local prototype, not a deployed multi-user service.
- `.ppt` is not supported; save older PowerPoint files as `.pptx` first.

## 6. Cleanup applied to this learning copy

The source package excludes the bundled `.venv`, Python cache files, local database files, and `.env` credentials from the archive. These are generated, machine-specific, private, or user-data files; they are not needed to learn or run the app. `.env.example` provides safe configuration names without including a real key. Upload validation now lists only formats the app actually supports.
