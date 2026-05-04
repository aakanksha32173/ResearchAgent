from pathlib import Path
import re
from dotenv import load_dotenv
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = BASE_DIR / "faiss_index"


def get_embeddings():
    return OllamaEmbeddings(model="nomic-embed-text")


def load_vectorstore():
    embeddings = get_embeddings()

    vectorstore = FAISS.load_local(
        str(INDEX_PATH),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    return vectorstore


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_named_sources(query: str):
    matches = re.findall(r"([A-Za-z0-9_\- .]+\.pdf)", query, flags=re.IGNORECASE)
    return [m.strip().lower() for m in matches]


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


def search(query: str, k: int = 5):
    vectorstore = load_vectorstore()

    # Retrieve more candidates first so filtering has enough documents to work with
    candidate_docs = vectorstore.similarity_search(query, k=max(40, k * 6))

    requested_sources = extract_named_sources(query)

    if requested_sources:
        filtered_docs = []

        for doc in candidate_docs:
            source = doc.metadata.get("source_file", doc.metadata.get("source", "")).lower()

            for req in requested_sources:
                if req == source or req in source or source in req:
                    filtered_docs.append(doc)
                    break

        if filtered_docs:
            candidate_docs = filtered_docs

    candidate_docs = deduplicate_docs(candidate_docs)

    return candidate_docs[:k]


if __name__ == "__main__":
    query = "Summarize the main contribution of decision tree flow based ids.pdf"
    # query = "What are the main findings of neural network in ebpf xdp.pdf?"
    # query = "Compare decision tree flow based ids.pdf and neural network in ebpf xdp.pdf"
    # query = "Which papers discuss eBPF performance?"
    # query = "Who are the authors of 978-3-031-57870-0_4.pdf?"

    docs = search(query, k=6)

    print(f"Query: {query}")
    for i, doc in enumerate(docs, start=1):
        meta = doc.metadata
        print("\n" + "=" * 60)
        print(f"Result {i}")
        print(f"Source file : {meta.get('source_file', meta.get('source', 'unknown'))}")
        print(f"Page        : {meta.get('page', 'unknown')}")
        print(doc.page_content[:700])