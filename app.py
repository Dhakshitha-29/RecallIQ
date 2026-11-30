import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
import database as db
from document_processor import extract_text, split_into_chunks
from ai_service import generate_flashcards, generate_quiz, AIServiceError
from analytics import accuracy, topic_summary

load_dotenv()
st.set_page_config(page_title="RecallIQ", page_icon="R", layout="wide")
db.init_db()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── Base ── */
:root { color-scheme: light; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
.stApp { background: #f4f6fb; color: #1a2236; }
[data-testid="stHeader"] { background: rgba(244,246,251,0.92); backdrop-filter: blur(10px); border-bottom: 1px solid #e8ecf4; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1320px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e8ecf4; }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.8rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #8494a9; font-size: 0.78rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.07em; margin-bottom: 0.5rem; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 0.2rem; }
[data-testid="stSidebar"] [role="radiogroup"] label { border-radius: 10px; padding: 0.6rem 0.85rem; transition: background 0.15s ease, color 0.15s ease; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #f0f4ff; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-weight: 600; font-size: 0.9rem; color: #3d4f6b; }

/* ── Brand header ── */
.riq-brand {
    display: flex;
    align-items: center;
    gap: 16px;
    margin: 0 0 1.8rem;
    padding: 1.4rem 1.8rem;
    border-radius: 18px;
    background: #ffffff;
    border: 1px solid #e8ecf4;
    border-left: 4px solid #635bff;
    box-shadow: 0 2px 12px rgba(20,32,60,0.05);
}
.riq-title { font-size: 1.55rem; font-weight: 800; letter-spacing: -0.04em; color: #1a2236; line-height: 1.2; }
.riq-subtitle { color: #7889a4; font-size: 0.88rem; margin-top: 4px; font-weight: 400; }

/* ── Typography ── */
h1, h2, h3 { color: #1a2236 !important; letter-spacing: -0.03em; font-family: 'Inter', sans-serif !important; }
h2 { font-size: 1.25rem !important; font-weight: 700 !important; margin-top: 0.5rem !important; }
h3 { font-size: 1.1rem !important; font-weight: 700 !important; }
p, label, .stCaption { color: #4e6080; }

/* ── Metrics ── */
[data-testid="stMetric"] { background: #fff; border: 1px solid #e8ecf4; padding: 18px 20px; border-radius: 16px; box-shadow: 0 2px 8px rgba(20,32,60,0.04); }
[data-testid="stMetricLabel"] { color: #7889a4; font-weight: 600; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.04em; }
[data-testid="stMetricValue"] { color: #1a2236; font-weight: 800; }
[data-testid="stPlotlyChart"] { background: #fff; border: 1px solid #e8ecf4; border-radius: 16px; padding: 12px; }

/* ── Inputs ── */
.stTextInput input, .stTextArea textarea, .stNumberInput input { border-radius: 10px !important; border-color: #dce3ef !important; font-family: 'Inter', sans-serif !important; }
.stTextInput input:focus, .stTextArea textarea:focus { border-color: #635bff !important; box-shadow: 0 0 0 3px rgba(99,91,255,0.1) !important; }
[data-baseweb="select"] > div { border-color: #dce3ef; border-radius: 10px; }
[data-testid="stFileUploader"] section { border: 1.5px dashed #c7d2fe; background: #fafbff; border-radius: 14px; }

/* ── Buttons ── */
div.stButton > button, div.stFormSubmitButton > button {
    border-radius: 10px;
    min-height: 2.5rem;
    font-weight: 600;
    font-size: 0.9rem;
    border: 1px solid #dce3ef;
    background: #ffffff;
    color: #3d4f6b;
    transition: all 0.15s ease;
    font-family: 'Inter', sans-serif !important;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 5px 16px rgba(58,72,120,0.10);
    border-color: #a5b4fc;
    background: #fafbff;
}
div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(135deg, #5b5cf0, #7c4dff);
    color: white;
    border: 0;
    box-shadow: 0 4px 14px rgba(99,91,255,0.3);
}
div.stButton > button[kind="primary"]:hover, div.stFormSubmitButton > button[kind="primary"]:hover {
    box-shadow: 0 6px 20px rgba(99,91,255,0.4);
    transform: translateY(-1px);
}

/* ── Alerts / expanders / dividers ── */
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stExpander"] { background: #fff; border: 1px solid #e8ecf4; border-radius: 12px; overflow: hidden; }
hr { border-color: #eaecf4; margin: 1.2rem 0; }
[data-testid="stDataFrame"] { border: 1px solid #e8ecf4; border-radius: 12px; overflow: hidden; }

/* ── Checkbox ── */
[data-testid="stCheckbox"] label p { color: #4e6080; font-weight: 500; }

/* ── Responsive ── */
@media (max-width: 768px) {
    .block-container { padding-left: 1rem; padding-right: 1rem; }
    .riq-brand { padding: 1rem 1.2rem; }
    .riq-title { font-size: 1.3rem; }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="riq-brand">
  <div>
    <div class="riq-title">RecallIQ</div>
    <div class="riq-subtitle">Your personal AI study space. Learn smarter. Remember longer.</div>
  </div>
</div>
""", unsafe_allow_html=True)

pages = ["Dashboard", "Study materials", "Flashcards", "Quiz studio", "Mistake Detective & Revision"]
page = st.sidebar.radio("Navigate", pages)
materials = db.list_materials()

def material_selector(key="material_select"):
    if not materials:
        st.info("Upload study material first in **Study materials**.")
        return None
    options = {f'{m["filename"]} — {m["subject"] or "Uncategorised"} (ID {m["id"]})': m["id"] for m in materials}
    selected = st.selectbox("Choose study material", list(options.keys()), key=key)
    return options[selected]

def content_for(material_id, topic=""):
    material = db.get_material(material_id)
    if not material:
        return ""
    content = material["content"]
    if topic.strip():
        # Keep content selection conservative: topic search, with full content fallback if no match.
        matches = [chunk for chunk in split_into_chunks(content) if topic.casefold() in chunk.casefold()]
        if matches:
            return "\n\n".join(matches)[:45000]
    return content[:45000]

if page == "Dashboard":
    totals, attempts, topics, recent = db.dashboard_data()
    overall = accuracy(totals["correct"], totals["attempted"])
    cols = st.columns(5)
    for col, label, value in zip(cols, ["Materials", "Flashcards", "Quizzes completed", "Questions attempted", "Overall accuracy"],
                                 [totals["materials"], totals["flashcards"], totals["quizzes"], totals["attempted"], f"{overall}%"]):
        col.metric(label, value)
    st.subheader("Your learning progress")
    if attempts:
        df = pd.DataFrame([dict(a) for a in attempts])
        df["Attempt"] = range(1, len(df) + 1)
        left, right = st.columns(2)
        with left:
            st.plotly_chart(px.line(df, x="Attempt", y="score", markers=True, title="Quiz scores over attempts",
                                    labels={"score": "Score (%)"}), use_container_width=True)
        with right:
            topic_data = topic_summary(topics)
            if topic_data:
                tdf = pd.DataFrame(topic_data)
                st.plotly_chart(px.bar(tdf, x="topic", y="accuracy", title="Topic-wise accuracy",
                                       labels={"topic": "Topic", "accuracy": "Accuracy (%)"}, range_y=[0, 100]),
                                use_container_width=True)
            else:
                st.info("Complete a quiz to see topic-wise performance.")
        st.subheader("Topics to revisit")
        topic_data = topic_summary(topics)
        if topic_data:
            for item in topic_data:
                st.write(f"**{item['topic']}** — {item['status']} · {item['accuracy']}% from {item['attempted']} question(s)")
        else:
            st.info("No topic results yet.")
        st.subheader("Recent activity")
        st.dataframe(pd.DataFrame([dict(x) for x in recent]) if recent else pd.DataFrame(), use_container_width=True, hide_index=True)
    else:
        st.info("Your dashboard will fill with real statistics after you generate a quiz and submit an attempt. No sample statistics are shown.")

elif page == "Study materials":
    st.subheader("Add study material")
    st.write("Upload a document or paste notes. Text extraction happens locally; the extracted content is saved in your local SQLite database.")
    with st.form("upload_form"):
        uploaded = st.file_uploader("Upload PDF, PPTX, DOCX, or TXT (max 20 MB)", type=["pdf", "pptx", "docx", "txt"])
        pasted = st.text_area("Or paste notes here", height=160, placeholder="Paste your study notes…")
        subject = st.text_input("Subject / course (optional)")
        submit = st.form_submit_button("Process and save material", type="primary")
    if submit:
        try:
            if uploaded is not None:
                extracted = extract_text(uploaded)
                filename = uploaded.name
            else:
                extracted = pasted.strip()
                filename = "Pasted notes"
            if not extracted:
                st.error("No text could be extracted. If this is a scanned PDF, OCR is not included; try a text-based PDF or paste the notes.")
            else:
                material_id = db.add_material(filename, subject, extracted)
                st.success(f"Saved material (ID {material_id}) with {len(extracted):,} characters.")
                st.session_state["preview_material_id"] = material_id
        except Exception as exc:
            st.error(str(exc))
    preview_id = st.session_state.get("preview_material_id")
    if preview_id:
        material = db.get_material(preview_id)
        if material:
            with st.expander("Review extracted text", expanded=True):
                st.text_area("Extracted content", material["content"], height=250, key=f"preview_{preview_id}")
    st.subheader("Saved materials")
    if materials:
        st.dataframe(pd.DataFrame([dict(m) for m in materials]), use_container_width=True, hide_index=True)
        with st.expander("View saved material text"):
            chosen = material_selector("view_material")
            if chosen:
                row = db.get_material(chosen)
                st.text_area("Stored text", row["content"], height=240, key=f"saved_text_{chosen}")
    else:
        st.info("No materials saved yet.")

elif page == "Flashcards":
    import json as _json
    import random

    # ── Helper: parse the card's answer field ──────────────────────────────
    def parse_card_content(card):
        """
        Cards generated after the update store title in 'question' and a JSON
        blob containing summary/key_points/memory_tip in 'answer'.
        Older cards stored plain text in both fields.
        This helper returns a unified dict so the display code is simple.
        """
        title = card["question"]  # always the concept title or legacy question text
        raw_answer = card["answer"]
        try:
            data = _json.loads(raw_answer)
            if isinstance(data, dict) and "summary" in data:
                # New revision-note format
                return {
                    "title": title,
                    "summary": data.get("summary", ""),
                    "key_points": data.get("key_points", []),
                    "memory_tip": data.get("memory_tip", ""),
                    "is_legacy": False,
                }
        except (ValueError, TypeError):
            pass
        # Legacy Q&A format — show it gracefully as a two-field card
        return {
            "title": title,
            "summary": "",
            "key_points": [raw_answer] if raw_answer else [],
            "memory_tip": "",
            "is_legacy": True,
        }

    # ── Page header ────────────────────────────────────────────────────────
    st.subheader("AI flashcard generator — Quick Revision")
    material_id = material_selector("flashcard_material")

    if material_id:
        # ── Generation controls ────────────────────────────────────────────
        topic = st.text_input("Topic or chapter (optional)", key="fc_topic")
        count = st.slider("Number of flashcards", 1, 20, 8)
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)

        if st.button("Generate flashcards with Gemini", type="primary"):
            try:
                selected_content = content_for(material_id, topic)
                if len(selected_content.strip()) < 40:
                    st.error("This material has too little text for reliable generation.")
                else:
                    with st.spinner("Gemini is reading your material and generating revision cards…"):
                        chunks = split_into_chunks(selected_content)
                        # Send a focused chunk set to Gemini; one request keeps things simple.
                        cards = generate_flashcards("\n\n".join(chunks[:4]), count, topic, difficulty)
                        ids = db.save_flashcards(material_id, cards)
                    st.success(f"Gemini generated and saved {len(ids)} revision cards.")
                    # Reset the card index so we start from card 1 after generation
                    st.session_state["fc_index"] = 0
                    st.session_state.pop("fc_card_order", None)
            except AIServiceError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Could not generate flashcards: {exc}")

        # ── Load saved cards ───────────────────────────────────────────────
        show_due = st.checkbox("Show only cards due for revision", value=False)
        all_cards = db.list_flashcards(material_id, due_only=show_due)

        if all_cards:
            st.divider()

            # ── Navigation state ───────────────────────────────────────────
            # fc_card_order holds the display order (list of row indices into all_cards).
            # Shuffle randomises this list; Previous/Next move through it.
            if "fc_card_order" not in st.session_state or \
               len(st.session_state["fc_card_order"]) != len(all_cards):
                # Initialise or refresh if the number of cards changed
                st.session_state["fc_card_order"] = list(range(len(all_cards)))
                st.session_state["fc_index"] = 0

            order = st.session_state["fc_card_order"]
            total = len(order)

            # Clamp index in case cards were added/removed
            if "fc_index" not in st.session_state:
                st.session_state["fc_index"] = 0
            idx = max(0, min(st.session_state["fc_index"], total - 1))

            # ── Navigation buttons ─────────────────────────────────────────
            nav_left, nav_mid, nav_right = st.columns([1, 1, 1])
            with nav_left:
                if st.button("Previous", disabled=(idx == 0)):
                    st.session_state["fc_index"] = idx - 1
                    st.rerun()
            with nav_mid:
                if st.button("Shuffle"):
                    shuffled = list(range(len(all_cards)))
                    random.shuffle(shuffled)
                    st.session_state["fc_card_order"] = shuffled
                    st.session_state["fc_index"] = 0
                    st.rerun()
            with nav_right:
                if st.button("Next", disabled=(idx == total - 1)):
                    st.session_state["fc_index"] = idx + 1
                    st.rerun()

            # ── Get the current card ───────────────────────────────────────
            card = all_cards[order[idx]]
            content = parse_card_content(card)

            # Determine subject label from the material filename
            chosen_material = db.get_material(material_id)
            subject_label = chosen_material["subject"] or chosen_material["filename"] if chosen_material else "Study Material"

            # ── Card display ───────────────────────────────────────────────
            st.markdown(f"""
<style>
.riq-card {{
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 20px;
    padding: 2rem 2.2rem;
    box-shadow: 0 4px 24px rgba(20,32,60,.07);
    margin: 0.5rem 0 1.2rem;
}}
.riq-card-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.2rem;
}}
.riq-subject-badge {{
    background: linear-gradient(135deg, #eef2ff, #f5f3ff);
    border: 1px solid #c7d2fe;
    color: #4338ca;
    padding: 0.3rem 0.85rem;
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.01em;
}}
.riq-card-counter {{
    color: #94a3b8;
    font-size: 0.84rem;
    font-weight: 600;
}}
.riq-card-title {{
    font-size: 1.45rem;
    font-weight: 800;
    color: #172033;
    letter-spacing: -0.03em;
    margin-bottom: 0.5rem;
}}
.riq-summary {{
    color: #475569;
    font-size: 0.97rem;
    margin-bottom: 1.1rem;
    line-height: 1.55;
}}
.riq-memory-tip {{
    background: linear-gradient(135deg, #fefce8, #fef9c3);
    border: 1px solid #fde68a;
    border-left: 4px solid #f59e0b;
    border-radius: 12px;
    padding: 0.75rem 1.1rem;
    margin-top: 1.1rem;
    color: #78350f;
    font-size: 0.91rem;
}}
.riq-legacy-note {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 0.6rem 1rem;
    color: #64748b;
    font-size: 0.82rem;
    margin-top: 0.8rem;
}}
</style>
<div class="riq-card">
  <div class="riq-card-header">
    <span class="riq-subject-badge">{subject_label} — Quick Revision</span>
    <span class="riq-card-counter">Card {idx + 1} of {total} — {card['difficulty']}</span>
  </div>
  <div class="riq-card-title">{content['title']}</div>
  {"<div class='riq-summary'>" + content['summary'] + "</div>" if content['summary'] else ""}
</div>
""", unsafe_allow_html=True)

            # Key points rendered with st.markdown for proper bullet formatting
            if content["key_points"]:
                st.markdown("**Key points:**")
                for point in content["key_points"]:
                    st.markdown(f"- {point}")

            # Memory tip in a distinct styled callout
            if content["memory_tip"]:
                st.markdown(f"""
<div class="riq-memory-tip">
  <strong>Memory tip:</strong> {content['memory_tip']}
</div>
""", unsafe_allow_html=True)

            # Subtle notice for legacy Q&A cards so students know the format
            if content["is_legacy"]:
                st.markdown("""
<div class="riq-legacy-note">
  This is an older flashcard in Q&A format. Generate new cards to get the revision-note style.
</div>
""", unsafe_allow_html=True)

            st.divider()

            # ── Bookmark ───────────────────────────────────────────────────
            st.checkbox(
                "Bookmarked",
                value=bool(card["bookmarked"]),
                key=f"bookmark_{card['id']}",
                on_change=lambda cid=card["id"], k=f"bookmark_{card['id']}":
                    db.toggle_bookmark(cid, st.session_state[k])
            )

            # ── Edit card expander ─────────────────────────────────────────
            with st.expander("Edit this card"):
                if content["is_legacy"]:
                    # Legacy mode: edit question and answer as plain text
                    q = st.text_input("Question / Title", value=card["question"], key=f"editq_{card['id']}")
                    ans = st.text_area("Answer", value=card["answer"], key=f"edita_{card['id']}")
                else:
                    # Revision-note mode: edit fields individually, save back as JSON
                    q = st.text_input("Concept Title", value=content["title"], key=f"editq_{card['id']}")
                    new_summary = st.text_area("Summary", value=content["summary"], key=f"edits_{card['id']}")
                    new_kp_raw = st.text_area(
                        "Key points (one per line)",
                        value="\n".join(content["key_points"]),
                        height=120,
                        key=f"editkp_{card['id']}"
                    )
                    new_tip = st.text_input("Memory tip (optional)", value=content["memory_tip"], key=f"edittip_{card['id']}")
                    import json as _json2
                    ans = _json2.dumps({
                        "summary": new_summary,
                        "key_points": [p.strip() for p in new_kp_raw.split("\n") if p.strip()],
                        "memory_tip": new_tip,
                    }, ensure_ascii=False)

                tp = st.text_input("Topic", value=card["topic"], key=f"editt_{card['id']}")
                diff = st.selectbox(
                    "Difficulty", ["Easy", "Medium", "Hard"],
                    index=["Easy", "Medium", "Hard"].index(
                        card["difficulty"] if card["difficulty"] in ["Easy", "Medium", "Hard"] else "Medium"
                    ),
                    key=f"editd_{card['id']}"
                )
                if st.button("Save edits", key=f"savecard_{card['id']}"):
                    db.update_flashcard(
                        card["id"], q, ans, tp, diff,
                        st.session_state.get(f"bookmark_{card['id']}", bool(card["bookmarked"]))
                    )
                    st.success("Card updated.")
                    st.rerun()

            if card["source_ref"]:
                st.caption("Source: " + card["source_ref"])

        elif show_due:
            st.info("No cards are due right now. Come back later or uncheck the due filter.")
        else:
            st.info("No saved flashcards for this material yet. Generate some with Gemini above.")

elif page == "Quiz studio":
    st.subheader("AI quiz studio")
    material_id = material_selector("quiz_material")
    if material_id:
        topic = st.text_input("Topic or chapter (optional)", key="quiz_topic")
        count = st.slider("Number of questions", 1, 20, 10)
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1, key="quiz_difficulty")
        question_type = st.selectbox("Question type", ["MCQ", "True/False", "Fill in the blank", "Short answer"])
        if st.button("Generate quiz with Gemini", type="primary"):
            try:
                selected_content = content_for(material_id, topic)
                if len(selected_content.strip()) < 40:
                    st.error("This material has too little text for reliable quiz generation.")
                else:
                    with st.spinner("Gemini is generating questions from your notes…"):
                        questions = generate_quiz(selected_content, count, topic, difficulty, question_type)
                        quiz_id = db.save_quiz(material_id, f"{topic or 'General'} quiz", topic, difficulty, question_type, questions)
                    st.success(f"Gemini generated and saved {len(questions)} questions. Quiz ID: {quiz_id}")
                    st.session_state["active_quiz_id"] = quiz_id
            except AIServiceError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Could not generate quiz: {exc}")
        quizzes = db.list_quizzes(material_id)
        if quizzes:
            st.divider()
            st.subheader("Saved quizzes")
            quiz_options = {f'{q["title"]} · {q["question_count"]} questions · ID {q["id"]}': q["id"] for q in quizzes}
            default_id = st.session_state.get("active_quiz_id")
            labels = list(quiz_options.keys())
            default_index = next((i for i, label in enumerate(labels) if quiz_options[label] == default_id), 0)
            selected_label = st.selectbox("Choose a quiz to take", labels, index=default_index)
            quiz_id = quiz_options[selected_label]
            quiz, questions = db.get_quiz(quiz_id)
            if st.button("Start / restart selected quiz"):
                st.session_state["taking_quiz_id"] = quiz_id
                st.session_state.pop("submitted_quiz_id", None)
                st.session_state.pop("quiz_answers", None)
                st.rerun()
            if st.session_state.get("taking_quiz_id") == quiz_id and st.session_state.get("submitted_quiz_id") != quiz_id:
                st.markdown("### Answer the questions")
                answers = []
                with st.form(f"take_quiz_{quiz_id}"):
                    for i, q in enumerate(questions):
                        st.markdown(f"**{i+1}. {q['question']}**")
                        st.caption(f"Topic: {q['topic']} · {q['difficulty']}")
                        key = f"answer_{quiz_id}_{q['id']}"
                        if q["question_type"] == "MCQ":
                            opts = q["options"]
                            labels = [f"{o['label']}. {o['text']}" for o in opts]
                            picked = st.radio("Choose one", ["— Select —"] + labels, key=key, label_visibility="collapsed")
                            answers.append(picked.split(". ", 1)[0] if picked != "— Select —" else "")
                        elif q["question_type"] == "True/False":
                            picked = st.radio("Choose one", ["— Select —", "True", "False"], key=key, label_visibility="collapsed")
                            answers.append("" if picked == "— Select —" else picked)
                        else:
                            picked = st.text_input("Your answer", key=key)
                            answers.append(picked)
                    submitted = st.form_submit_button("Submit quiz", type="primary")
                if submitted:
                    attempt_id, score, checked = db.save_attempt(quiz_id, answers, questions)
                    st.session_state["submitted_quiz_id"] = quiz_id
                    st.session_state["last_quiz_result"] = {"attempt_id": attempt_id, "score": score, "checked": checked}
                    st.rerun()
            result = st.session_state.get("last_quiz_result")
            if st.session_state.get("submitted_quiz_id") == quiz_id and result:
                st.divider()
                st.subheader("Mistake Detective — results")
                st.metric("Score", f"{result['score']}%")
                st.write(f"{sum(1 for x in result['checked'] if x['correct'])} correct out of {len(result['checked'])}.")
                for i, item in enumerate(result["checked"], start=1):
                    q = item["question"]
                    with st.expander(f"{'Correct' if item['correct'] else 'Incorrect'} — Question {i}: {q['question']}"):
                        st.write("**Your answer:**", item["submitted"] or "(No answer)")
                        st.write("**Correct answer:**", q["correct_answer"])
                        st.write("**Explanation:**", q["explanation"])
                        if not item["correct"]:
                            st.write(f"**Suggested revision:** Review the topic **{q['topic']}**, then create a targeted quiz.")
                        if q["source_ref"]:
                            st.caption("Source: " + q["source_ref"])
        else:
            st.info("Generate a quiz with Gemini to begin.")

elif page == "Mistake Detective & Revision":
    st.subheader("Mistake Detective")
    totals, attempts, topics, recent = db.dashboard_data()
    summaries = topic_summary(topics)
    if summaries:
        for item in summaries:
            st.write(f"**{item['topic']}** — {item['status']} · {item['accuracy']}% accuracy · {item['attempted']} attempted")
            if item["status"] == "Needs practice":
                st.caption("Recommended: review this topic's flashcards and generate a targeted AI quiz.")
            elif item["status"] == "Not enough data":
                st.caption("Answer at least 3 questions on this topic before RecallIQ classifies it.")
    else:
        st.info("Complete quizzes to identify topics that may need practice.")
    st.divider()
    st.subheader("Flashcards due for revision")
    due = db.list_flashcards(due_only=True)
    if due:
        st.write(f"{len(due)} card(s) due today or earlier.")
        for card in due[:30]:
            st.markdown(f"- **{card['topic']}** — {card['question']}")
    else:
        st.success("No cards are currently due. Generate flashcards to start a revision schedule.")
    st.subheader("Difficult flashcards")
    difficult = db.list_flashcards(difficult_only=True)
    if difficult:
        for card in difficult[:20]:
            st.markdown(f"- **{card['topic']}** — {card['question']} (next review: {card['next_review']})")
    else:
        st.info("Cards marked difficult will appear here.")
