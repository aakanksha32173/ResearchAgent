from agents.router_agent import route_question
from agents.retriever_agent import retrieve_context
from agents.writer_agent import write_answer, write_web_answer
from agents.web_search_agent import web_search
from langchain_community.chat_models import ChatOllama

try:
    from upload_indexer import search_uploaded_docs
except ImportError:
    search_uploaded_docs = None


def resolve_question(question: str, active_pdf: str = None) -> str:
    if not active_pdf:
        return question

    q = question.lower()

    this_doc_phrases = [
        "this document",
        "this paper",
        "this pdf",
        "uploaded document",
        "newly uploaded",
        "newly updated pdf",
        "new pdf",
        "newly added pdf",
    ]

    if any(phrase in q for phrase in this_doc_phrases):
        return f"{question} {active_pdf}"

    return question


def detect_mode(question: str, selected_mode: str = "auto") -> str:
    q = question.strip().lower()

    if not q:
        return "general"

    general_inputs = {
        "hi",
        "hello",
        "hey",
        "how are you",
        "how are you?",
        "thanks",
        "thank you",
        "ok",
        "okay",
    }

    web_keywords = [
        "latest",
        "current",
        "recent",
        "today",
        "news",
        "new developments",
        "2025",
        "2026",
        "web",
        "internet",
        "online",
    ]

    research_keywords = [
        "paper",
        "pdf",
        "document",
        "summarize",
        "summary",
        "compare",
        "findings",
        "results",
        "method",
        "methodology",
        "contribution",
        "dataset",
        "evaluation",
        "author",
        "authors",
        "title",
        "ebpf",
        "xdp",
        "ids",
        "security",
    ]

    if selected_mode != "auto":
        return selected_mode

    if q in general_inputs or len(q.split()) <= 3:
        return "general"

    # latest/current queries should try web first
    if any(word in q for word in web_keywords):
        return "web"

    if any(word in q for word in research_keywords):
        return "local"

    return "general"


def answer_general(question: str) -> str:
    llm = ChatOllama(model="llama3", temperature=0)
    response = llm.invoke(
        f"""
You are a helpful assistant.
Answer this as a normal conversation.
Do not use research-paper context unless the user asks about papers, PDFs, documents, methods, findings, authors, or citations.

Question:
{question}
"""
    )
    return response.content


def web_answer_failed(answer: str) -> bool:
    failure_phrases = [
        "could not find sufficient information",
        "insufficient information",
        "not enough information",
        "no relevant information",
    ]
    return any(phrase in answer.lower() for phrase in failure_phrases)


def answer_from_local_pdfs(question: str, active_pdf: str = None) -> str:
    resolved_question = resolve_question(question, active_pdf)

    route = route_question(resolved_question)
    docs = retrieve_context(resolved_question, k=8)

    return write_answer(
        question=route["question"],
        task_type=route["task_type"],
        docs=docs,
    )


def run_multiagent(question: str, mode: str = "auto", active_pdf: str = None) -> str:
    if not question or not question.strip():
        return "Please enter a question."

    selected_mode = detect_mode(question, selected_mode=mode)

    if selected_mode == "general":
        return answer_general(question)

    if selected_mode == "web":
        results = web_search(question, max_results=5)
        web_answer = write_web_answer(question, results)

        if web_answer_failed(web_answer):
            local_answer = answer_from_local_pdfs(question, active_pdf=active_pdf)
            return (
                "I could not find enough useful information from web search, "
                "so I checked the indexed PDFs instead.\n\n"
                + local_answer
            )

        return web_answer

    if selected_mode == "upload":
        if search_uploaded_docs is None:
            return "Upload search is not available because upload_indexer.py was not found."

        resolved_question = resolve_question(question, active_pdf)
        route = route_question(resolved_question)
        docs = search_uploaded_docs(resolved_question, k=8)

        return write_answer(
            question=route["question"],
            task_type=route["task_type"],
            docs=docs,
        )

    return answer_from_local_pdfs(question, active_pdf=active_pdf)


if __name__ == "__main__":
    question = "latest developments in eBPF security"
    result = run_multiagent(question, mode="auto", active_pdf=None)

    print("\n" + "=" * 80)
    print(result)