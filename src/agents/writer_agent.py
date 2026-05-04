from langchain_community.chat_models import ChatOllama
import re


def normalize_text(text: str) -> str:
    # Remove numeric citations like [1], [11]
    text = re.sub(r"\[[0-9]+\]", "", text)
    text = re.sub(r"\[[0-9,\-\s]+\]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_named_sources(question: str):
    matches = re.findall(r"([A-Za-z0-9_\- .]+\.pdf)", question, flags=re.IGNORECASE)
    return [m.strip() for m in matches]


def is_metadata_query(question: str):
    q = question.lower()
    keywords = ["author", "authors", "who wrote", "written by", "title"]
    return any(k in q for k in keywords)


def format_docs(docs):
    parts = []

    for doc in docs:
        source = doc.metadata.get("source_file", "unknown")
        page = doc.metadata.get("page", "unknown")
        text = normalize_text(doc.page_content)

        if len(text) > 1600:
            text = text[:1600] + "..."

        parts.append(f"[Source: {source}, Page: {page}]\n{text}")

    return "\n\n".join(parts)


def build_prompt(question: str, task_type: str, context: str) -> str:
    named_sources = extract_named_sources(question)

    # 🔥 Strong source control
    if len(named_sources) == 1:
        source_rule = f"""
The user is asking about ONLY this PDF:
{named_sources[0]}

Use ONLY this PDF.
Ignore ALL other PDFs.
"""
    elif len(named_sources) > 1:
        source_rule = f"""
The user is asking about ONLY these PDFs:
{", ".join(named_sources)}

Use ONLY these PDFs.
"""
    else:
        source_rule = """
If the user refers to 'this paper' or 'this document',
use ONLY the active uploaded PDF.
Do NOT mix sources.
"""

    # 🔥 Metadata handling (CRITICAL FIX)
    metadata_rule = ""
    if is_metadata_query(question):
        metadata_rule = """
IMPORTANT:
- Authors and title are usually at the beginning of the document (Page 0 or 1).
- Carefully scan the context for names near the title.
- Do NOT say "not found" unless absolutely no names appear.
"""

    base_rules = f"""
You are a careful research assistant.

Use ONLY the provided context.
Do NOT invent facts.
Do NOT use outside knowledge.

{source_rule}

{metadata_rule}

Citation rules:
- Ignore original citations like [1], [11]
- Use ONLY this format: [source_file, Page: page_number]
- Do NOT include a claim without citation

If the answer is not clearly supported:
"I could not find sufficient information in the retrieved documents."
"""

    # ---------------- TASK TYPES ----------------

    if task_type == "compare":
        return f"""
{base_rules}

Compare the papers.

Summary:
<2–5 sentences>

Paper 1:
- <point> [source_file, Page]

Paper 2:
- <point> [source_file, Page]

Comparison:
- <difference> [source_file, Page]

Question:
{question}

Context:
{context}
"""

    if task_type == "findings":
        return f"""
{base_rules}

Focus on results and findings only.

Summary:
<2–5 sentences>

Key Findings:
- <finding> [source_file, Page]
- <finding> [source_file, Page]

Question:
{question}

Context:
{context}
"""

    if task_type == "concept":
        return f"""
{base_rules}

Explain concept and where it appears.

Summary:
<2–5 sentences>

Relevant Papers:
- <paper>: <usage> [source_file, Page]

Question:
{question}

Context:
{context}
"""

    # 🔥 Metadata response format
    if is_metadata_query(question):
        return f"""
{base_rules}

Answer ONLY the metadata asked (e.g., authors/title).

Summary:
<short answer>

Answer:
- <metadata info> [source_file, Page]

Question:
{question}

Context:
{context}
"""

    # Default
    return f"""
{base_rules}

Summary:
<2–5 sentences>

Key Points:
- <point> [source_file, Page]
- <point> [source_file, Page]

Question:
{question}

Context:
{context}
"""


def clean_model_output(answer: str) -> str:
    answer = re.sub(r"\[[0-9]+\]", "", answer)
    answer = re.sub(r"\[[0-9,\-\s]+\]", "", answer)
    return answer.strip()


def write_answer(question: str, task_type: str, docs):
    if not docs:
        return "I could not find sufficient information in the retrieved documents."

    context = format_docs(docs)

    llm = ChatOllama(model="llama3", temperature=0)
    prompt = build_prompt(question, task_type, context)

    response = llm.invoke(prompt)
    return clean_model_output(response.content)


def format_web_results(results):
    parts = []

    for i, item in enumerate(results, start=1):
        title = item.get("title", "Untitled")
        url = item.get("href", item.get("url", ""))
        body = normalize_text(item.get("body", item.get("content", "")))

        parts.append(
            f"[Web Source {i}]\nTitle: {title}\nURL: {url}\nContent: {body[:1200]}"
        )

    return "\n\n".join(parts)


def write_web_answer(question: str, web_results):
    if not web_results:
        return "I could not find sufficient information in the web search results."

    context = format_web_results(web_results)

    llm = ChatOllama(model="llama3", temperature=0)

    prompt = f"""
Answer using ONLY web results.

Summary:
<2–5 sentences>

Key Points:
- <point> [Web Source 1]
- <point> [Web Source 2]

Question:
{question}

Context:
{context}
"""

    response = llm.invoke(prompt)
    return response.content