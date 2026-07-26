"""
app.py
-------
AI-Powered Student Study Assistant
Mini Project on Artificial Intelligence, Machine Learning & Prompt Engineering

Run with:
    streamlit run app.py

Make sure you have trained the ML model first:
    python train_model.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from utils import db_utils, ml_utils, prompt_utils, ai_utils

# ---------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

db_utils.init_db()

# ---------------------------------------------------------------------
# GLOBAL STYLES
# ---------------------------------------------------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        color: #1E3A8A;
        margin-bottom: 0rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .card {
        background-color: #F3F4F6;
        padding: 1.2rem;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1E3A8A, #3B82F6);
        color: white;
        padding: 1.1rem;
        border-radius: 14px;
        text-align: center;
    }
    .badge-easy { background-color: #DCFCE7; color: #166534; padding: 3px 10px; border-radius: 8px; font-weight: 600;}
    .badge-medium { background-color: #FEF9C3; color: #854D0E; padding: 3px 10px; border-radius: 8px; font-weight: 600;}
    .badge-hard { background-color: #FEE2E2; color: #991B1B; padding: 3px 10px; border-radius: 8px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)


def difficulty_badge(level):
    css_class = {"Easy": "badge-easy", "Medium": "badge-medium", "Hard": "badge-hard"}.get(level, "badge-medium")
    return f'<span class="{css_class}">{level}</span>'


# ---------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------------------
st.sidebar.markdown("## 🎓 Study Assistant")
st.sidebar.caption(f"AI Mode: **{ai_utils.get_mode()}**")

PAGES = [
    "Home",
    "Ask AI",
    "Notes Generator",
    "Quiz Generator",
    "Difficulty Predictor",
    "Prompt Engineering Lab",
    "Prompt Improver",
    "Study Planner",
    "Dashboard",
    "About Project",
]
page = st.sidebar.radio("Navigate", PAGES, label_visibility="collapsed")
st.sidebar.markdown("---")
st.sidebar.info("💡 Tip: Every action you take here is logged and shown on your Dashboard.")

SUBJECT_OPTIONS = ["Mathematics", "Physics", "Computer Science", "Chemistry",
                    "Biology", "English", "History", "Data Science", "Other"]

# =======================================================================
# HOME
# =======================================================================
if page == "Home":
    st.markdown('<div class="main-title">AI-Powered Student Study Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">A Mini Project on Artificial Intelligence, '
                'Machine Learning &amp; Prompt Engineering</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    total_quizzes, avg_score = db_utils.get_quiz_stats()
    topics_count = db_utils.get_unique_topics_count()
    dist = db_utils.get_topics_distribution()

    with col1:
        st.markdown(f'<div class="metric-card"><h2>{total_quizzes}</h2>Quizzes Attempted</div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h2>{avg_score}%</h2>Average Score</div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><h2>{topics_count}</h2>Topics Studied</div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><h2>{sum(dist.values())}</h2>Total Activities</div>', unsafe_allow_html=True)

    st.write("")
    st.markdown("### 🚀 What can you do here?")
    c1, c2, c3, c4 = st.columns(4)
    features = [
        ("🤖 Ask AI", "Get instant Short / Detailed / Exam-style answers to your questions."),
        ("📝 Notes Generator", "Turn any topic into structured, exam-ready study notes."),
        ("❓ Quiz Generator", "Auto-generate MCQs and test yourself instantly."),
        ("📊 Difficulty Predictor", "ML model predicts if a topic is Easy, Medium, or Hard."),
        ("🧪 Prompt Engineering Lab", "See how 5 different prompting techniques change AI answers."),
        ("✨ Prompt Improver", "Turn a vague prompt into a well-structured one."),
        ("📅 Study Planner", "Get a day-wise plan based on your available time."),
        ("📈 Dashboard", "Track your quizzes, scores, and study activity."),
    ]
    cols = [c1, c2, c3, c4]
    for i, (title, desc) in enumerate(features):
        with cols[i % 4]:
            st.markdown(f'<div class="card"><b>{title}</b><br><span style="font-size:0.9rem;color:#4B5563">{desc}</span></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.caption("Use the sidebar to navigate between modules. This project combines a "
               "Machine Learning classifier with multiple Prompt Engineering techniques "
               "inside a single Streamlit application.")

# =======================================================================
# ASK AI
# =======================================================================
elif page == "Ask AI":
    st.markdown("## 🤖 AI Question Answering")
    st.caption("Ask any question and choose how detailed you want the answer to be.")

    with st.form("ask_ai_form"):
        question = st.text_area("Enter your question", placeholder="e.g. What is backpropagation in neural networks?")
        col1, col2 = st.columns(2)
        with col1:
            subject = st.selectbox("Subject", SUBJECT_OPTIONS)
        with col2:
            answer_mode = st.radio("Answer type", ["Short Answer", "Detailed Answer", "Exam Answer"], horizontal=True)
        submitted = st.form_submit_button("Get Answer", type="primary")

    if submitted:
        if not question.strip():
            st.warning("Please enter a question first.")
        else:
            with st.spinner("Generating answer..."):
                answer = ai_utils.get_answer(question, answer_mode)
                pred, probs = ml_utils.predict_difficulty(question, subject)
                db_utils.log_topic_activity(question[:60], subject, pred, "Ask AI")
            st.success("Answer generated!")
            if pred:
                st.markdown(f"**Predicted difficulty:** {difficulty_badge(pred)}", unsafe_allow_html=True)
            st.markdown(answer)

# =======================================================================
# NOTES GENERATOR
# =======================================================================
elif page == "Notes Generator":
    st.markdown("## 📝 Smart Notes Generator")
    st.caption("Paste or type a topic and get structured study notes instantly.")

    with st.form("notes_form"):
        topic = st.text_area("Enter topic / paste study material", placeholder="e.g. Activation Functions in Deep Learning")
        subject = st.selectbox("Subject", SUBJECT_OPTIONS)
        submitted = st.form_submit_button("Generate Notes", type="primary")

    if submitted:
        if not topic.strip():
            st.warning("Please enter a topic first.")
        else:
            with st.spinner("Generating notes..."):
                notes = ai_utils.get_notes(topic)
                pred, probs = ml_utils.predict_difficulty(topic, subject)
                db_utils.log_topic_activity(topic[:60], subject, pred, "Notes Generator")
            st.success("Notes generated!")
            if pred:
                st.markdown(f"**Predicted difficulty:** {difficulty_badge(pred)}", unsafe_allow_html=True)
            st.markdown(notes)
            st.download_button("⬇️ Download Notes (.txt)", notes, file_name=f"{topic[:30]}_notes.txt")

# =======================================================================
# QUIZ GENERATOR
# =======================================================================
elif page == "Quiz Generator":
    st.markdown("## ❓ Quiz Generator")
    st.caption("Generate MCQs from any topic and test yourself.")

    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = None
        st.session_state.quiz_topic = ""
        st.session_state.quiz_subject = ""

    with st.form("quiz_setup_form"):
        topic = st.text_input("Topic for the quiz", placeholder="e.g. Supervised Learning")
        subject = st.selectbox("Subject", SUBJECT_OPTIONS)
        num_q = st.slider("Number of questions", 3, 5, 5)
        submitted = st.form_submit_button("Generate Quiz", type="primary")

    if submitted and topic.strip():
        st.session_state.quiz_data = ai_utils.get_quiz(topic, num_q)
        st.session_state.quiz_topic = topic
        st.session_state.quiz_subject = subject
        st.session_state.quiz_answers = {}

    if st.session_state.quiz_data:
        st.markdown(f"### Quiz: {st.session_state.quiz_topic}")
        with st.form("quiz_attempt_form"):
            for i, q in enumerate(st.session_state.quiz_data):
                st.markdown(f"**Q{i+1}. {q['question']}**")
                choice = st.radio("Select an option", q["options"], key=f"q_{i}", label_visibility="collapsed")
                st.session_state.quiz_answers[i] = q["options"].index(choice)
                st.write("")
            check = st.form_submit_button("Submit Quiz", type="primary")

        if check:
            score = 0
            for i, q in enumerate(st.session_state.quiz_data):
                user_ans = st.session_state.quiz_answers.get(i)
                correct = q["answer_index"]
                if user_ans == correct:
                    score += 1
                    st.markdown(f"Q{i+1}: ✅ Correct")
                else:
                    st.markdown(f"Q{i+1}: ❌ Incorrect — correct answer: **{q['options'][correct]}**")
            total = len(st.session_state.quiz_data)
            st.success(f"🎯 Final Score: {score} / {total} ({round(score/total*100)}%)")
            db_utils.log_quiz_attempt(st.session_state.quiz_topic, st.session_state.quiz_subject, score, total)
            db_utils.log_topic_activity(st.session_state.quiz_topic, st.session_state.quiz_subject, None, "Quiz Generator")

# =======================================================================
# DIFFICULTY PREDICTOR (ML)
# =======================================================================
elif page == "Difficulty Predictor":
    st.markdown("## 📊 Difficulty Prediction (Machine Learning)")
    st.caption("This uses a TF-IDF + Logistic Regression model trained on a labeled dataset "
               "of questions (data/questions.csv). Run `python train_model.py` first if you "
               "haven't already.")

    model, vectorizer = ml_utils.load_model()
    if model is None:
        st.error("⚠️ Model not found. Please run `python train_model.py` in your project "
                  "folder to train and save the model before using this page.")
    else:
        with st.form("predict_form"):
            question = st.text_area("Enter a question or topic")
            subject = st.selectbox("Subject", SUBJECT_OPTIONS)
            submitted = st.form_submit_button("Predict Difficulty", type="primary")

        if submitted:
            if not question.strip():
                st.warning("Please enter a question or topic.")
            else:
                pred, probs = ml_utils.predict_difficulty(question, subject)
                db_utils.log_topic_activity(question[:60], subject, pred, "Difficulty Predictor")
                st.markdown(f"### Predicted Difficulty: {difficulty_badge(pred)}", unsafe_allow_html=True)

                prob_df = pd.DataFrame({"Difficulty": list(probs.keys()), "Probability": list(probs.values())})
                fig = px.bar(prob_df, x="Difficulty", y="Probability", color="Difficulty",
                             color_discrete_map={"Easy": "#22C55E", "Medium": "#EAB308", "Hard": "#EF4444"},
                             range_y=[0, 1])
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.markdown("#### Model info (for viva)")
        st.write("- Algorithm: Logistic Regression")
        st.write("- Feature extraction: TF-IDF (unigrams + bigrams)")
        st.write("- Input features: Question text + Subject")
        st.write("- Output classes: Easy, Medium, Hard")
        with st.expander("View training dataset sample"):
            df = pd.read_csv("data/questions.csv")
            st.dataframe(df.head(15), use_container_width=True)

# =======================================================================
# PROMPT ENGINEERING LAB
# =======================================================================
elif page == "Prompt Engineering Lab":
    st.markdown("## 🧪 Prompt Engineering Lab")
    st.caption("See how the SAME topic produces a different prompt (and answer) depending on "
               "the prompting technique used.")

    with st.form("prompt_lab_form"):
        topic = st.text_input("Enter a topic or question", placeholder="e.g. Explain Gradient Descent")
        subject = st.selectbox("Subject", SUBJECT_OPTIONS)
        technique = st.selectbox("Choose a prompting technique", prompt_utils.PROMPT_TECHNIQUES)
        extra_context = ""
        if technique == "Context-based":
            extra_context = st.text_input("Optional: custom context", placeholder="e.g. I have an exam tomorrow and only 20 minutes")
        submitted = st.form_submit_button("Generate", type="primary")

    if submitted:
        if not topic.strip():
            st.warning("Please enter a topic first.")
        else:
            built_prompt = prompt_utils.build_prompt(technique, topic, subject, extra_context)
            st.info(prompt_utils.PROMPT_TECHNIQUE_DESCRIPTIONS[technique])

            st.markdown("#### 🔧 Prompt sent to the AI")
            st.code(built_prompt, language="text")

            with st.spinner("Generating AI response..."):
                response = ai_utils.generate_ai_response(built_prompt)
                db_utils.log_topic_activity(topic[:60], subject, None, f"Prompt Lab ({technique})")

            st.markdown("#### 💬 AI Response")
            st.markdown(response)

    st.markdown("---")
    st.markdown("#### Compare all techniques at once")
    compare_topic = st.text_input("Topic to compare across all techniques", key="compare_topic")
    if st.button("Compare All 5 Techniques"):
        if not compare_topic.strip():
            st.warning("Enter a topic above first.")
        else:
            tabs = st.tabs(prompt_utils.PROMPT_TECHNIQUES)
            for tab, technique in zip(tabs, prompt_utils.PROMPT_TECHNIQUES):
                with tab:
                    built_prompt = prompt_utils.build_prompt(technique, compare_topic)
                    st.code(built_prompt, language="text")
                    response = ai_utils.generate_ai_response(built_prompt)
                    st.markdown(response)

# =======================================================================
# PROMPT IMPROVER
# =======================================================================
elif page == "Prompt Improver":
    st.markdown("## ✨ Prompt Improvement Tool")
    st.caption("Enter a vague or poorly written prompt, and see it rewritten into a clear, "
               "well-structured prompt using prompt-engineering best practices.")

    raw_prompt = st.text_area("Your original prompt", placeholder="e.g. tell me about neural network")
    if st.button("Improve Prompt", type="primary"):
        if not raw_prompt.strip():
            st.warning("Please enter a prompt first.")
        else:
            improved = prompt_utils.improve_prompt(raw_prompt)
            with st.spinner("Getting AI response using the improved prompt..."):
                response = ai_utils.generate_ai_response(improved)
                db_utils.log_topic_activity(raw_prompt[:60], "", None, "Prompt Improver")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("#### 📝 Original Prompt")
                st.code(raw_prompt, language="text")
            with col2:
                st.markdown("#### ✅ Improved Prompt")
                st.code(improved, language="text")

            st.markdown("#### 💬 AI Response (using improved prompt)")
            st.markdown(response)

# =======================================================================
# STUDY PLANNER
# =======================================================================
elif page == "Study Planner":
    st.markdown("## 📅 Study Plan Generator")
    st.caption("Get a day-wise study plan tailored to your available time and topic difficulty.")

    with st.form("planner_form"):
        topic = st.text_input("Subject / Topic", placeholder="e.g. Deep Learning Unit 1")
        days = st.number_input("Number of available days", min_value=1, max_value=60, value=5)
        difficulty = st.select_slider("Difficulty level", options=["Easy", "Medium", "Hard"], value="Medium")
        submitted = st.form_submit_button("Generate Study Plan", type="primary")

    if submitted:
        if not topic.strip():
            st.warning("Please enter a topic first.")
        else:
            with st.spinner("Building your study plan..."):
                plan = ai_utils.get_study_plan(topic, days, difficulty)
                db_utils.log_topic_activity(topic[:60], "", difficulty, "Study Planner")
            st.markdown(plan)
            st.download_button("⬇️ Download Study Plan (.txt)", plan, file_name=f"{topic[:30]}_study_plan.txt")

# =======================================================================
# DASHBOARD
# =======================================================================
elif page == "Dashboard":
    st.markdown("## 📈 Student Dashboard")

    total_quizzes, avg_score = db_utils.get_quiz_stats()
    topics_count = db_utils.get_unique_topics_count()
    dist = db_utils.get_topics_distribution()

    col1, col2, col3 = st.columns(3)
    col1.metric("Quizzes Attempted", total_quizzes)
    col2.metric("Average Quiz Score", f"{avg_score}%")
    col3.metric("Topics Studied", topics_count)

    st.markdown("### Topic Difficulty Distribution")
    if sum(dist.values()) > 0:
        dist_df = pd.DataFrame({"Difficulty": list(dist.keys()), "Count": list(dist.values())})
        fig = px.pie(dist_df, names="Difficulty", values="Count",
                     color="Difficulty",
                     color_discrete_map={"Easy": "#22C55E", "Medium": "#EAB308", "Hard": "#EF4444"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No topics studied yet. Use Ask AI, Notes Generator, or the Difficulty Predictor to see stats here.")

    st.markdown("### Recent Activities")
    recent = db_utils.get_recent_activities(15)
    if recent:
        recent_df = pd.DataFrame(recent, columns=["Topic", "Subject", "Difficulty", "Activity Type", "Timestamp"])
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No activity logged yet.")

# =======================================================================
# ABOUT PROJECT
# =======================================================================
elif page == "About Project":
    st.markdown("## ℹ️ About This Project")
    st.markdown("""
**Project Title:** AI-Powered Student Study Assistant Using Machine Learning and Prompt Engineering

**Objective:** Build an intelligent web application that helps students study more effectively
using Machine Learning and Prompt Engineering techniques.

**Core Machine Learning Component:**
A TF-IDF + Logistic Regression classifier trained on a labeled dataset of student questions
predicts whether a topic/question is **Easy**, **Medium**, or **Hard**. This is visible on the
**Difficulty Predictor** page along with accuracy, confusion matrix, and classification report
(generated by `train_model.py`).

**Core Prompt Engineering Component:**
The **Prompt Engineering Lab** demonstrates 5 techniques — Zero-shot, Few-shot, Role-based,
Structured, and Context-based prompting — showing exactly how the underlying prompt text
changes, and how that affects the AI's response. The **Prompt Improver** tool shows how a
vague prompt can be rewritten into a clear, well-structured one.

**Tech Stack:** Python, Streamlit, Pandas, NumPy, Scikit-learn, TF-IDF/NLP, Plotly, SQLite.

**Note on AI responses:** This app works even without a paid LLM API key — see the
"AI Mode" indicator in the sidebar. If no key is configured it automatically uses a
built-in offline/demo response generator so the entire app remains usable for a live
college demonstration.
    """)
    st.caption("See README.md and the project report documents for full details, "
               "installation steps, and viva questions.")
