"""
prompt_utils.py
----------------
This module is the heart of the PROMPT ENGINEERING part of the project.
It builds the actual prompt text sent to the AI model using five
well-known prompting techniques:

    1. Zero-shot prompting     -> ask directly, no examples given
    2. Few-shot prompting      -> give the model 1-2 examples first
    3. Role-based prompting    -> ask the model to act as a persona (e.g. "You are a professor")
    4. Structured prompting    -> force a specific output format/template
    5. Context-based prompting -> supply background context before the question

It also contains the "Prompt Improvement Tool" which rewrites a poor,
vague prompt into a clearer, well-structured prompt using a rule-based
prompt-engineering technique (no external AI call is required for this,
which makes it fast and demo-friendly, but it can also be sent to the
LLM for improvement if an API key is configured).
"""


def build_prompt(technique: str, topic: str, subject: str = "", extra: str = "") -> str:
    """
    Builds the final prompt string according to the chosen technique.
    This is exactly what gets sent to the LLM -- shown to the user so they
    can SEE how prompt engineering changes the instructions given to the AI.
    """
    subject_part = f" (Subject: {subject})" if subject else ""

    if technique == "Zero-shot":
        prompt = f"Answer the following question clearly and concisely{subject_part}:\n\n{topic}"

    elif technique == "Few-shot":
        prompt = (
            "Here are two examples of good, simple answers to student questions:\n\n"
            "Q: What is gravity?\n"
            "A: Gravity is a force that pulls objects toward each other, like the Earth pulling "
            "everything down towards its center.\n\n"
            "Q: What is a variable in programming?\n"
            "A: A variable is a named container used to store a value that can change during "
            "the execution of a program.\n\n"
            f"Now answer this question in the same simple style{subject_part}:\n"
            f"Q: {topic}\nA:"
        )

    elif technique == "Role-based":
        prompt = (
            f"You are an experienced and friendly {subject or 'subject'} professor who explains "
            "concepts in a simple way for college students preparing for exams. "
            f"Explain the following topic/question to your student:\n\n{topic}"
        )

    elif technique == "Structured":
        prompt = (
            f"Explain the following topic{subject_part} using EXACTLY this structure:\n"
            "1. Definition\n"
            "2. Key Points (3-5 bullet points)\n"
            "3. Example\n"
            "4. Summary in one line\n\n"
            f"Topic: {topic}"
        )

    elif technique == "Context-based":
        context = extra or (
            f"The student is currently preparing for a college-level exam in {subject or 'this subject'} "
            "and has limited time, so the explanation should be exam-focused and easy to memorize."
        )
        prompt = f"Context: {context}\n\nBased on this context, answer the following:\n{topic}"

    else:
        prompt = topic

    return prompt


def improve_prompt(raw_prompt: str) -> str:
    """
    Rule-based Prompt Improvement Tool.
    Converts a short/vague prompt into a well-structured, detailed prompt
    by applying common prompt-engineering best practices:
        - Add a clear role/persona
        - Add explicit task instruction
        - Add desired output format
        - Add a tone/audience constraint
    This demonstrates the CONCEPT of prompt improvement without requiring
    an external API call (works fully offline/demo mode).
    """
    raw_prompt = raw_prompt.strip()
    if not raw_prompt:
        return ""

    improved = (
        f"You are a helpful and knowledgeable tutor. "
        f"A student has asked the following, possibly unclear, question: \"{raw_prompt}\". "
        f"Please:\n"
        f"1. Interpret the intent of the question clearly.\n"
        f"2. Provide a well-structured, step-by-step explanation.\n"
        f"3. Use simple language suitable for a college student.\n"
        f"4. Give one small example if relevant.\n"
        f"5. End with a one-line summary."
    )
    return improved


PROMPT_TECHNIQUES = [
    "Zero-shot",
    "Few-shot",
    "Role-based",
    "Structured",
    "Context-based",
]

PROMPT_TECHNIQUE_DESCRIPTIONS = {
    "Zero-shot": "The AI is asked the question directly with no prior examples. Fast, but answer quality depends fully on the model's own knowledge.",
    "Few-shot": "The AI is shown a couple of example Q&A pairs before the real question, so it mimics the style and depth of those examples.",
    "Role-based": "The AI is told to act as a specific persona (e.g. a professor), which changes tone, depth, and vocabulary of the answer.",
    "Structured": "The AI is forced to answer using a fixed template (Definition, Key Points, Example, Summary), giving consistent, exam-ready notes.",
    "Context-based": "The AI is given background context (e.g. exam is tomorrow, keep it short) before the question, making the answer more relevant to the situation.",
}
