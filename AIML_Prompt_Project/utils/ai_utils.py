"""
ai_utils.py
------------
Handles AI-generated responses for the whole application.

Design decision (important for your viva):
    Since a paid LLM API key may not always be available during a college
    demo, this module works in TWO modes:

    1. LIVE MODE  -> If an API key is found (Anthropic or OpenAI) in
       Streamlit secrets / environment variables, real API calls are made.
    2. DEMO MODE  -> If no API key is configured, the app automatically
       falls back to a rule-based / template response generator so the
       ENTIRE application still works end-to-end for a live demonstration,
       without ever crashing or needing internet access.

This satisfies the project requirement: "If a paid API is unavailable,
design the project so it can also work with a free/local model or demo
responses."
"""

import os
import random
import streamlit as st

# ---------------------------------------------------------------------
# Try to detect an API key. Supports Anthropic (Claude) or OpenAI.
# Put your key in .streamlit/secrets.toml as:
#   ANTHROPIC_API_KEY = "sk-ant-..."
#   or
#   OPENAI_API_KEY = "sk-..."
# ---------------------------------------------------------------------
def _get_api_key(name):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.environ.get(name)


ANTHROPIC_API_KEY = _get_api_key("ANTHROPIC_API_KEY")
OPENAI_API_KEY = _get_api_key("OPENAI_API_KEY")

LIVE_MODE = bool(ANTHROPIC_API_KEY or OPENAI_API_KEY)


def get_mode() -> str:
    return "LIVE (Real LLM API)" if LIVE_MODE else "DEMO (Offline Template Mode)"


def _call_anthropic(prompt: str) -> str:
    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    response = client.messages.create(
        model="claude-3-5-haiku-20241022",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def _call_openai(prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=600,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------
# DEMO MODE generators -- rule-based, deterministic-ish, offline
# ---------------------------------------------------------------------
def _demo_answer(topic: str, mode: str = "Short Answer") -> str:
    topic_clean = topic.strip().rstrip("?")
    if mode == "Short Answer":
        return (
            f"**{topic_clean.capitalize()}** refers to a core concept that can be understood by "
            f"breaking it into its basic definition and one key example. In short: it is the "
            f"fundamental idea behind '{topic_clean}', commonly used/applied in this subject area."
        )
    elif mode == "Detailed Answer":
        return (
            f"**Detailed Explanation of: {topic_clean}**\n\n"
            f"1. **Definition:** {topic_clean.capitalize()} is a concept that describes a specific "
            f"idea or process relevant to this topic.\n"
            f"2. **Explanation:** It works by connecting related sub-concepts together, forming the "
            f"foundation for more advanced ideas in this subject.\n"
            f"3. **Example:** A simple example would involve applying '{topic_clean}' to a real "
            f"situation to see how it behaves in practice.\n"
            f"4. **Why it matters:** Understanding this helps in grasping later, more complex topics "
            f"that build on it."
        )
    else:  # Exam Answer
        return (
            f"**Exam-style Answer: {topic_clean.capitalize()}**\n\n"
            f"*Definition:* {topic_clean.capitalize()} is defined as the concept/process central to "
            f"this question.\n\n"
            f"*Key Points:*\n"
            f"- Point 1: Core idea explained briefly.\n"
            f"- Point 2: Important characteristic or formula.\n"
            f"- Point 3: One real-world or academic example.\n\n"
            f"*Conclusion:* This makes '{topic_clean}' an important concept to remember for the exam."
        )


def _demo_notes(topic: str) -> str:
    topic_clean = topic.strip()
    return (
        f"## Study Notes: {topic_clean.capitalize()}\n\n"
        f"**Definition:**\n"
        f"{topic_clean.capitalize()} is a key concept in this subject that describes an important "
        f"idea, process, or rule students need to understand.\n\n"
        f"**Important Points:**\n"
        f"- Point 1: Basic definition and origin of the concept.\n"
        f"- Point 2: How it is applied or calculated.\n"
        f"- Point 3: Common mistakes students make while studying this.\n"
        f"- Point 4: How it connects to other topics in the syllabus.\n\n"
        f"**Example:**\n"
        f"A simple example illustrating '{topic_clean}' in practice, showing step-by-step how it "
        f"is used or observed.\n\n"
        f"**Summary:**\n"
        f"In short, '{topic_clean}' is essential to understand as it forms the base for related "
        f"exam questions."
    )


def _demo_quiz(topic: str, num_questions: int = 5):
    """Generates simple template-based MCQs for demo mode."""
    quiz = []
    templates = [
        {
            "q": "What is the primary focus of {topic}?",
            "options": [
                f"Understanding the core idea behind {topic}",
                "An unrelated topic from a different subject",
                "A historical event with no technical relevance",
                "None of the above",
            ],
            "answer": 0,
        },
        {
            "q": "Which of the following best describes {topic}?",
            "options": [
                "A random unrelated concept",
                f"A fundamental concept explained in the {topic} chapter",
                "A programming language",
                "A geographic location",
            ],
            "answer": 1,
        },
        {
            "q": "{topic} is most commonly used in which context?",
            "options": [
                "Cooking recipes",
                "Sports commentary",
                "Its relevant academic/technical field",
                "Weather forecasting",
            ],
            "answer": 2,
        },
        {
            "q": "Why is understanding {topic} important for exams?",
            "options": [
                "It is not important at all",
                "It forms the base for related advanced topics",
                "It is only a fun fact",
                "It has no academic value",
            ],
            "answer": 1,
        },
        {
            "q": "Which skill is most useful while studying {topic}?",
            "options": [
                "Memorization only",
                "Ignoring the topic",
                "Conceptual understanding with examples",
                "Guessing randomly",
            ],
            "answer": 2,
        },
    ]
    random.shuffle(templates)
    for i in range(min(num_questions, len(templates))):
        t = templates[i]
        quiz.append({
            "question": t["q"].format(topic=topic),
            "options": t["options"],
            "answer_index": t["answer"],
        })
    return quiz


def _demo_study_plan(topic: str, days: int, difficulty: str) -> str:
    plan = [f"## {days}-Day Study Plan: {topic.capitalize()} (Difficulty: {difficulty})\n"]
    if days <= 0:
        days = 1
    per_day_focus = [
        "Understand basic definitions and key terms",
        "Study core concepts and formulas in detail",
        "Solve practice problems / previous year questions",
        "Revise important points and make short notes",
        "Attempt a self-quiz and review weak areas",
        "Deep dive into advanced/derivation-based questions" if difficulty == "Hard" else "Revise with real-world examples",
        "Final quick revision using notes and formula sheet",
    ]
    for d in range(1, days + 1):
        focus = per_day_focus[(d - 1) % len(per_day_focus)]
        plan.append(f"**Day {d}:** {focus} for *{topic}*.")
    plan.append(f"\n**Tip:** Since this topic is rated **{difficulty}**, "
                 f"{'spend extra time on fundamentals and examples.' if difficulty == 'Hard' else 'a steady daily revision routine should be enough.'}")
    return "\n".join(plan)


# ---------------------------------------------------------------------
# PUBLIC FUNCTIONS used by the Streamlit pages
# ---------------------------------------------------------------------
def generate_ai_response(prompt: str) -> str:
    """Generic function: send prompt to live API if available, else demo fallback."""
    if LIVE_MODE:
        try:
            if ANTHROPIC_API_KEY:
                return _call_anthropic(prompt)
            elif OPENAI_API_KEY:
                return _call_openai(prompt)
        except Exception as e:
            return f"⚠️ Live API call failed ({e}). Showing demo response instead.\n\n" + _demo_answer(prompt)
    # Demo fallback: use the prompt itself as the "topic"
    return _demo_answer(prompt, mode="Detailed Answer")


def get_answer(topic: str, answer_mode: str) -> str:
    if LIVE_MODE:
        prompt = f"Answer this student question as a '{answer_mode}': {topic}"
        try:
            return generate_ai_response(prompt)
        except Exception:
            pass
    return _demo_answer(topic, answer_mode)


def get_notes(topic: str) -> str:
    if LIVE_MODE:
        prompt = (
            f"Create structured study notes on '{topic}' including Definition, Important Points, "
            f"Example, and Summary."
        )
        try:
            return generate_ai_response(prompt)
        except Exception:
            pass
    return _demo_notes(topic)


def get_quiz(topic: str, num_questions: int = 5):
    # Quiz generation kept in demo/template mode by default for reliability
    # and consistent JSON structure (LIVE mode could be added by asking the
    # LLM to output JSON and parsing it, following the same pattern used
    # for other Ask AI / Notes features).
    return _demo_quiz(topic, num_questions)


def get_study_plan(topic: str, days: int, difficulty: str) -> str:
    if LIVE_MODE:
        prompt = f"Create a {days}-day study plan for the topic '{topic}' which is {difficulty} difficulty."
        try:
            return generate_ai_response(prompt)
        except Exception:
            pass
    return _demo_study_plan(topic, days, difficulty)
