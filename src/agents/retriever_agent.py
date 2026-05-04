from retrieve import search
import re


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_named_sources(query: str):
    matches = re.findall(r"([A-Za-z0-9_\- .]+\.pdf)", query, flags=re.IGNORECASE)
    return [m.strip().lower() for m in matches]


def is_metadata_query(question: str) -> bool:
    q = question.lower()
    keywords = [
        "author",
        "authors",
        "who wrote",
        "written by",
        "name the authors",
        "title",
        "doi",
        "published",
        "publication",
        "conference",
        "journal",
    ]
    return any(k in q for k in keywords)


def is_noisy_chunk(text: str, allow_short_chunks: bool = False) -> bool:
    if not text:
        return True

    cleaned = normalize_text(text)
    lower = cleaned.lower()

    if len(cleaned) < 120 and not allow_short_chunks:
        return True

    bad_markers = [
        "authorized licensed use limited to",
        "restrictions apply",
        "all rights reserved",
        "copyright",
        "references",
        "bibliography",
        "table i",
        "table ii",
        "table iii",
        "table iv",
        "figure 1",
        "figure 2",
        "figure 3",
        "figure 4",
        "figure 5",
        "figure 6",
        "figure 7",
        "figure 8",
        "pkt len",
        "syn flag cnt",
        "fwd seg size",
        "subflow fwd",
        "idle std",
        "idle mean",
        "idle min",
        "idle max",
    ]

    if any(marker in lower for marker in bad_markers):
        return True

    digit_ratio = sum(c.isdigit() for c in cleaned) / max(len(cleaned), 1)
    if digit_ratio > 0.25 and not allow_short_chunks:
        return True

    return False


def deduplicate_docs(docs):
    seen = set()
    unique_docs = []

    for doc in docs:
        source = doc.metadata.get("source_file", doc.metadata.get("source", "")).lower()
        page = doc.metadata.get("page", "unknown")
        text = normalize_text(doc.page_content)
        key = (source, page, text[:300])

        if key not in seen:
            seen.add(key)
            unique_docs.append(doc)

    return unique_docs


def filter_by_requested_sources(question: str, docs):
    requested_sources = extract_named_sources(question)

    if not requested_sources:
        return docs

    filtered_docs = []

    for doc in docs:
        source = doc.metadata.get("source_file", doc.metadata.get("source", "")).lower()

        if any(req in source or source in req for req in requested_sources):
            filtered_docs.append(doc)

    return filtered_docs if filtered_docs else docs


def page_number(doc):
    page = doc.metadata.get("page", 999)
    try:
        return int(page)
    except Exception:
        return 999


def retrieve_context(question: str, k: int = 8):
    """
    Retrieval flow:
    1. Retrieve large candidate set
    2. Strictly filter by named PDF if available
    3. Deduplicate
    4. For metadata questions, force first-page chunks to the front
    5. For normal questions, remove noisy chunks
    """
    docs = search(question, k=max(k * 5, 40))

    docs = filter_by_requested_sources(question, docs)
    docs = deduplicate_docs(docs)

    if is_metadata_query(question):
        docs = sorted(docs, key=page_number)

        cleaned_docs = [
            doc for doc in docs
            if not is_noisy_chunk(doc.page_content, allow_short_chunks=True)
        ]

        return cleaned_docs[:k] if cleaned_docs else docs[:k]

    cleaned_docs = [
        doc for doc in docs
        if not is_noisy_chunk(doc.page_content, allow_short_chunks=False)
    ]

    final_docs = cleaned_docs if cleaned_docs else docs
    return final_docs[:k]