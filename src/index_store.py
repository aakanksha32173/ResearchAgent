from pathlib import Path
from dotenv import load_dotenv

from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

from ingest import load_single_pdf
from chunking import chunk_documents

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = BASE_DIR / "faiss_index"
PAPERS_DIR = BASE_DIR / "data" / "papers"


def clean_text(text) -> str:
    if text is None:
        return ""

    text = str(text)
    text = text.replace("\x00", " ")
    text = " ".join(text.split())
    return text.strip()


def is_useful_page(text: str, page_number: int = None) -> bool:
    cleaned = clean_text(text)

    if not cleaned:
        return False

    lower = cleaned.lower()

    try:
        if page_number is not None and int(page_number) <= 1:
            return True
    except Exception:
        pass

    if len(cleaned) < 120:
        return False

    bad_markers = [
        "authorized licensed use limited to",
        "restrictions apply",
    ]

    if any(marker in lower for marker in bad_markers):
        return False

    return True


def build_index():
    pdf_files = sorted(PAPERS_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {PAPERS_DIR}")

    all_docs = []

    for pdf_file in pdf_files:
        docs = load_single_pdf(str(pdf_file))
        useful_docs = []

        for doc in docs:
            page_number = doc.metadata.get("page", None)
            doc.page_content = clean_text(doc.page_content)

            if is_useful_page(doc.page_content, page_number):
                doc.metadata["source_file"] = pdf_file.name
                useful_docs.append(doc)

        all_docs.extend(useful_docs)

        print(
            f"Loaded {pdf_file.name}: "
            f"kept {len(useful_docs)} useful pages out of {len(docs)}"
        )

    if not all_docs:
        raise ValueError("No useful document pages were found. Check PDF extraction quality.")

    chunks = chunk_documents(all_docs)

    texts = []
    metadatas = []

    for chunk in chunks:
        raw = getattr(chunk, "page_content", None)

        if raw is None:
            continue

        if isinstance(raw, (list, dict, tuple, set)):
            continue

        text = clean_text(raw)

        if len(text) < 20:
            continue

        if text.startswith("[") and text.endswith("]"):
            continue

        texts.append(text)
        metadatas.append(chunk.metadata)

    if not texts:
        raise ValueError("No valid text chunks were created after cleaning.")

    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    vectorstore = FAISS.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas,
    )

    vectorstore.save_local(str(INDEX_PATH))

    print(f"\nBuilt and saved FAISS index to: {INDEX_PATH}")
    print(f"PDFs indexed: {len(pdf_files)}")
    print(f"Total documents kept: {len(all_docs)}")
    print(f"Total chunks indexed: {len(texts)}")


if __name__ == "__main__":
    build_index()