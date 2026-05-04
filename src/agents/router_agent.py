import re


def extract_named_sources(question: str):
    matches = re.findall(r"([A-Za-z0-9_\- .]+\.pdf)", question, flags=re.IGNORECASE)
    return [m.strip() for m in matches]


def detect_question_type(question: str) -> str:
    q = question.lower()

    # 🔥 METADATA QUESTIONS (highest priority)
    if any(word in q for word in [
        "author",
        "authors",
        "who wrote",
        "written by",
        "title",
        "publication",
        "journal",
        "conference"
    ]):
        return "metadata"

    # 🔥 COMPARISON QUESTIONS
    if any(word in q for word in [
        "compare",
        "difference",
        "similarity",
        "vs",
        "versus"
    ]):
        return "compare"

    # 🔥 FINDINGS / RESULTS
    if any(word in q for word in [
        "findings",
        "results",
        "evaluation",
        "performance",
        "outcome"
    ]):
        return "findings"

    # 🔥 CONCEPT / TOPIC SEARCH
    if any(word in q for word in [
        "which papers",
        "mention",
        "discuss",
        "concept",
        "topic",
        "explain"
    ]):
        return "concept"

    # 🔥 DEFAULT (summary)
    return "summary"


def route_question(question: str):
    return {
        "question": question,
        "task_type": detect_question_type(question),
        "sources": extract_named_sources(question),
    }