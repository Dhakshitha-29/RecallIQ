"""SQLite storage for RecallIQ. All SQL values are passed as parameters."""
import sqlite3
from pathlib import Path
from datetime import date, timedelta

DB_PATH = Path(__file__).parent / "data" / "recalliq.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            subject TEXT DEFAULT '',
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS flashcards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_id INTEGER NOT NULL REFERENCES materials(id) ON DELETE CASCADE,
            topic TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            difficulty TEXT DEFAULT 'Medium',
            source_ref TEXT DEFAULT '',
            bookmarked INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'new',
            interval_days INTEGER NOT NULL DEFAULT 1,
            next_review TEXT NOT NULL DEFAULT '',
            last_review TEXT DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_id INTEGER NOT NULL REFERENCES materials(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            topic TEXT DEFAULT '',
            difficulty TEXT DEFAULT 'Medium',
            question_type TEXT DEFAULT 'MCQ',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
            topic TEXT NOT NULL,
            question TEXT NOT NULL,
            question_type TEXT NOT NULL,
            options_json TEXT NOT NULL DEFAULT '[]',
            correct_answer TEXT NOT NULL,
            explanation TEXT NOT NULL,
            difficulty TEXT DEFAULT 'Medium',
            source_ref TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
            score REAL NOT NULL,
            total INTEGER NOT NULL,
            correct INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS answer_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
            question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
            submitted_answer TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            feedback TEXT DEFAULT ''
        );
        """)

def add_material(filename, subject, content):
    with connect() as con:
        cur = con.execute(
            "INSERT INTO materials(filename, subject, content) VALUES (?, ?, ?)",
            (filename, subject.strip(), content)
        )
        return cur.lastrowid

def list_materials():
    with connect() as con:
        return con.execute("SELECT id, filename, subject, created_at FROM materials ORDER BY id DESC").fetchall()

def get_material(material_id):
    with connect() as con:
        return con.execute("SELECT * FROM materials WHERE id = ?", (material_id,)).fetchone()

def save_flashcards(material_id, cards):
    
    import json as _json
    with connect() as con:
        ids = []
        for card in cards:
            if "title" in card and "summary" in card:
                question_col = card["title"]  # title goes into the question column
                answer_col = _json.dumps({
                    "summary": card.get("summary", ""),
                    "key_points": card.get("key_points", []),
                    "memory_tip": card.get("memory_tip", ""),
                }, ensure_ascii=False)
            else:
                question_col = card.get("question", "")
                answer_col = card.get("answer", "")

            cur = con.execute("""
                INSERT INTO flashcards(material_id, topic, question, answer, difficulty, source_ref, next_review)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (material_id, card.get("topic", "General"), question_col, answer_col,
                  card.get("difficulty", "Medium"), card.get("source_ref", ""),
                  date.today().isoformat()))
            ids.append(cur.lastrowid)
        return ids

def list_flashcards(material_id=None, due_only=False, difficult_only=False):
    sql = """SELECT f.*, m.filename FROM flashcards f JOIN materials m ON m.id=f.material_id WHERE 1=1"""
    params = []
    if material_id is not None:
        sql += " AND f.material_id = ?"
        params.append(material_id)
    if due_only:
        sql += " AND f.next_review <= ?"
        params.append(date.today().isoformat())
    if difficult_only:
        sql += " AND f.status = 'difficult'"
    sql += " ORDER BY f.next_review, f.id"
    with connect() as con:
        return con.execute(sql, params).fetchall()

def update_flashcard(card_id, question, answer, topic, difficulty, bookmarked):
    with connect() as con:
        con.execute("""UPDATE flashcards SET question=?, answer=?, topic=?, difficulty=?, bookmarked=?
                       WHERE id=?""",
                    (question, answer, topic, difficulty, int(bookmarked), card_id))

def toggle_bookmark(card_id, bookmarked):
    with connect() as con:
        con.execute("UPDATE flashcards SET bookmarked=? WHERE id=?", (int(bookmarked), card_id))

def review_flashcard(card_id, recalled):
    """Easy recalled cards get longer intervals; difficult cards return tomorrow."""
    with connect() as con:
        row = con.execute("SELECT interval_days FROM flashcards WHERE id=?", (card_id,)).fetchone()
        if not row:
            return
        if recalled:
            interval = min(max(row["interval_days"], 1) * 2, 60)
            status = "known"
        else:
            interval = 1
            status = "difficult"
        next_date = (date.today() + timedelta(days=interval)).isoformat()
        con.execute("""UPDATE flashcards SET interval_days=?, status=?, next_review=?, last_review=?
                       WHERE id=?""", (interval, status, next_date, date.today().isoformat(), card_id))

def save_quiz(material_id, title, topic, difficulty, question_type, questions):
    import json
    with connect() as con:
        cur = con.execute(
            "INSERT INTO quizzes(material_id,title,topic,difficulty,question_type) VALUES (?,?,?,?,?)",
            (material_id, title, topic, difficulty, question_type)
        )
        quiz_id = cur.lastrowid
        for q in questions:
            con.execute("""INSERT INTO questions
                (quiz_id,topic,question,question_type,options_json,correct_answer,explanation,difficulty,source_ref)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (quiz_id, q["topic"], q["question"], q["question_type"],
                 json.dumps(q.get("options", [])), q["correct_answer"], q["explanation"],
                 q.get("difficulty", difficulty), q.get("source_ref", "")))
        return quiz_id

def list_quizzes(material_id=None):
    sql = """SELECT q.*, m.filename, (SELECT COUNT(*) FROM questions x WHERE x.quiz_id=q.id) AS question_count
             FROM quizzes q JOIN materials m ON m.id=q.material_id"""
    params = []
    if material_id is not None:
        sql += " WHERE q.material_id=?"
        params.append(material_id)
    sql += " ORDER BY q.id DESC"
    with connect() as con:
        return con.execute(sql, params).fetchall()

def get_quiz(quiz_id):
    import json
    with connect() as con:
        quiz = con.execute("SELECT * FROM quizzes WHERE id=?", (quiz_id,)).fetchone()
        if not quiz:
            return None, []
        questions = con.execute("SELECT * FROM questions WHERE quiz_id=? ORDER BY id", (quiz_id,)).fetchall()
        result = []
        for q in questions:
            item = dict(q)
            item["options"] = json.loads(item.pop("options_json") or "[]")
            result.append(item)
        return quiz, result

def save_attempt(quiz_id, answers, questions):
    """Score objective questions using stored answer keys; short answers use normalized matching."""
    correct = 0
    checked = []
    with connect() as con:
        cur = con.execute("INSERT INTO attempts(quiz_id,score,total,correct) VALUES (?,?,?,?)",
                          (quiz_id, 0, len(questions), 0))
        attempt_id = cur.lastrowid
        for q, submitted in zip(questions, answers):
            expected = str(q["correct_answer"]).strip()
            given = str(submitted or "").strip()
            normalized_expected = " ".join(expected.casefold().split()).strip(" .!?")
            normalized_given = " ".join(given.casefold().split()).strip(" .!?")
            is_correct = normalized_given == normalized_expected
            # MCQ answers are stored and submitted as option labels (A/B/C/D).
            if is_correct:
                correct += 1
            feedback = "Correct." if is_correct else "Review the explanation and try this topic again."
            con.execute("""INSERT INTO answer_records(attempt_id,question_id,submitted_answer,is_correct,feedback)
                           VALUES (?,?,?,?,?)""",
                        (attempt_id, q["id"], given, int(is_correct), feedback))
            checked.append({"question": q, "submitted": given, "correct": is_correct})
        score = round((correct / len(questions)) * 100, 2) if questions else 0
        con.execute("UPDATE attempts SET score=?, correct=? WHERE id=?", (score, correct, attempt_id))
    return attempt_id, score, checked

def dashboard_data():
    with connect() as con:
        totals = {
            "materials": con.execute("SELECT COUNT(*) FROM materials").fetchone()[0],
            "flashcards": con.execute("SELECT COUNT(*) FROM flashcards").fetchone()[0],
            "quizzes": con.execute("SELECT COUNT(*) FROM attempts").fetchone()[0],
            "attempted": con.execute("SELECT COALESCE(SUM(total),0) FROM attempts").fetchone()[0],
            "correct": con.execute("SELECT COALESCE(SUM(correct),0) FROM attempts").fetchone()[0],
        }
        attempts = con.execute("""SELECT a.id, a.score, a.total, a.correct, a.created_at, q.title
                                 FROM attempts a JOIN quizzes q ON q.id=a.quiz_id ORDER BY a.id""").fetchall()
        topics = con.execute("""SELECT qu.topic, COUNT(*) AS attempted,
                            SUM(ar.is_correct) AS correct
                            FROM answer_records ar
                            JOIN questions qu ON qu.id=ar.question_id
                            GROUP BY qu.topic ORDER BY qu.topic""").fetchall()
        recent = con.execute("""SELECT 'Quiz' AS kind, q.title AS label, a.created_at AS happened
                                FROM attempts a JOIN quizzes q ON q.id=a.quiz_id
                                UNION ALL
                                SELECT 'Flashcard' AS kind, f.question AS label, f.last_review AS happened
                                FROM flashcards f WHERE f.last_review <> ''
                                ORDER BY happened DESC LIMIT 8""").fetchall()
        return totals, attempts, topics, recent
