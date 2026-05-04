from duckduckgo_search import DDGS
import re


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def web_search(query: str, max_results: int = 5):
    results = []

    try:
        with DDGS() as ddgs:
            search_results = ddgs.text(query, max_results=max_results)

            for r in search_results:
                results.append({
                    "title": r.get("title", "Untitled"),
                    "href": r.get("href", ""),
                    "body": normalize_text(r.get("body", ""))[:1000]
                })

    except Exception as e:
        print(f"[Web Search Error]: {e}")

    return results


def format_web_results(results):
    if not results:
        return "No web results found."

    parts = []

    for i, item in enumerate(results, start=1):
        parts.append(
            f"[Web Source {i}]\n"
            f"Title: {item.get('title', 'Untitled')}\n"
            f"URL: {item.get('href', '')}\n"
            f"Content: {item.get('body', '')}"
        )

    return "\n\n".join(parts)