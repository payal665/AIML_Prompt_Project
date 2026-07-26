# 🎓 AI-Powered Student Study Assistant

A college mini project combining **Machine Learning** and **Prompt Engineering** to help students
study more effectively — built with Python and Streamlit.

> Subject: Artificial Intelligence & Machine Learning (AIML) and Prompt Engineering

---

## 📦 Folder Structure

```
AIML_Prompt_Project/
│
├── app.py                     # Main Streamlit application (all pages)
├── train_model.py             # Trains & saves the ML difficulty classifier
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── Mini_Project_Report.docx   # Full project report (abstract, methodology, viva Q&A, etc.)
│
├── data/
│   └── questions.csv          # Labelled dataset for difficulty classification
│
├── models/                    # Created after running train_model.py
│   ├── difficulty_model.pkl
│   ├── vectorizer.pkl
│   └── confusion_matrix.png
│
├── database/                  # Created automatically on first run
│   └── study_assistant.db     # SQLite database (quiz attempts, activity log)
│
├── utils/
│   ├── __init__.py
│   ├── ai_utils.py            # AI response generation (LIVE API or DEMO offline mode)
│   ├── ml_utils.py            # Loads model, predicts difficulty
│   ├── prompt_utils.py        # Builds prompts for 5 prompting techniques
│   └── db_utils.py            # SQLite read/write functions
│
└── pages/                     # (kept for structure; all pages are implemented
                                #  inside app.py via sidebar navigation for simplicity)
```

---

## 🧰 Step 1 — Install Requirements (Beginner-friendly, VS Code)

1. Install **Python 3.10+** from [python.org](https://www.python.org/downloads/) if you don't have it.
2. Install **VS Code** and open the `AIML_Prompt_Project` folder (`File → Open Folder`).
3. Open a terminal in VS Code: `` Ctrl + ` `` (backtick).
4. (Recommended) Create a virtual environment:
   ```bash
   python -m venv venv
   ```
   Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
5. Install all dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🤖 Step 2 — (Optional) Configure a Live AI API Key

The app works perfectly **without** any API key — it automatically uses a built-in offline
**Demo Mode** so every feature is usable in a live college demonstration.

If you *do* want real generative AI answers (LIVE Mode):

1. Create a folder named `.streamlit` inside `AIML_Prompt_Project/`.
2. Inside it, create a file named `secrets.toml` with:
   ```toml
   ANTHROPIC_API_KEY = "your-anthropic-key-here"
   # OR
   OPENAI_API_KEY = "your-openai-key-here"
   ```
3. Save the file. The sidebar of the app will now show **"AI Mode: LIVE (Real LLM API)"**.

> ⚠️ Never commit `secrets.toml` to GitHub — it is already excluded via `.gitignore` (see Step 6).

---

## 🧠 Step 3 — Train the Machine Learning Model

Before running the app for the first time, train the difficulty-prediction model:

```bash
python train_model.py
```

This will:
- Load `data/questions.csv`
- Clean and vectorize the text using TF-IDF
- Split into train/test sets (80/20)
- Train a Logistic Regression classifier
- Print Accuracy, Confusion Matrix, and Classification Report
- Save `models/difficulty_model.pkl`, `models/vectorizer.pkl`, and `models/confusion_matrix.png`

You should see output ending with:
```
Training complete. You can now run the Streamlit app:  streamlit run app.py
```

---

## 🚀 Step 4 — Run the Application

```bash
streamlit run app.py
```

This opens the app automatically in your browser at **http://localhost:8501**.
Use the sidebar to navigate: Home, Ask AI, Notes Generator, Quiz Generator, Difficulty
Predictor, Prompt Engineering Lab, Prompt Improver, Study Planner, Dashboard, About Project.

---

## 🗂️ Step 5 — Upload to GitHub

1. Create a new repository on [github.com](https://github.com) (e.g. `ai-study-assistant`).
2. In VS Code terminal, inside the `AIML_Prompt_Project` folder:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: AI Study Assistant mini project"
   git branch -M main
   git remote add origin https://github.com/<your-username>/ai-study-assistant.git
   git push -u origin main
   ```
3. Create a `.gitignore` file (if not already present) with:
   ```
   venv/
   __pycache__/
   .streamlit/secrets.toml
   database/*.db
   models/*.pkl
   ```
   > Note: it's fine to keep `models/*.pkl` out of Git since anyone can regenerate them by
   > running `python train_model.py`.

---

## ☁️ Step 6 — Deployment (Streamlit Community Cloud — Free)

1. Push your project to GitHub (Step 5).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **"New app"**, select your repository, branch `main`, and main file `app.py`.
4. Under **Advanced settings → Secrets**, paste your API key(s) in the same TOML format
   shown in Step 2 (only if you want LIVE mode; otherwise skip — Demo Mode works fine).
5. Click **Deploy**. Streamlit Cloud will install `requirements.txt` and launch your app.
6. ⚠️ Important: Since the trained `.pkl` model files are usually excluded from Git, add a
   small startup step so the cloud app trains the model automatically if missing. You can do
   this by adding this snippet at the very top of `app.py` (optional, already handled
   gracefully by the Difficulty Predictor page, which shows an instructive error if the
   model file is missing — you can instead just include the `.pkl` files in your repo for
   the simplest deployment).

---

## 📝 What Each Page Does

| Page | Description |
|---|---|
| **Home** | Overview, quick stats, feature cards |
| **Ask AI** | Ask a question, choose Short / Detailed / Exam answer style |
| **Notes Generator** | Converts any topic into structured notes (definition, points, example, summary) |
| **Quiz Generator** | Auto-generates MCQs, scores your attempt, logs it to the dashboard |
| **Difficulty Predictor** | ML model (TF-IDF + Logistic Regression) predicts Easy/Medium/Hard with probability chart |
| **Prompt Engineering Lab** | Compare Zero-shot, Few-shot, Role-based, Structured, Context-based prompts side-by-side |
| **Prompt Improver** | Rewrites a vague prompt into a clear, structured one |
| **Study Planner** | Generates a day-wise study plan based on subject, days available, and difficulty |
| **Dashboard** | Charts and tables of quiz attempts, average score, topic distribution, recent activity |
| **About Project** | Summary of the project for quick reference during a demo |

---

## 📚 Project Report

See **`Mini_Project_Report.docx`** for the full write-up: Abstract, Problem Statement,
Objectives, Methodology, System Architecture, Algorithms Used, Expected Results, Advantages &
Limitations, Future Scope, Conclusion, and Viva Questions with Answers.

---

## 🧪 Tech Stack

Python · Streamlit · Pandas · NumPy · Scikit-learn · TF-IDF (NLP) · Matplotlib/Plotly · SQLite ·
(Optional) Anthropic / OpenAI API for live AI responses.

---

## ❓ Troubleshooting

- **"Model not found" error on Difficulty Predictor page** → Run `python train_model.py` first.
- **`ModuleNotFoundError`** → Make sure your virtual environment is activated, then re-run
  `pip install -r requirements.txt`.
- **Port already in use** → Run `streamlit run app.py --server.port 8502` instead.
