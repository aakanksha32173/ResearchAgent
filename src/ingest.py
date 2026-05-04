from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader


def load_single_pdf(pdf_path: str):
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()   # one Document per page in common usage
    return docs


if __name__ == "__main__":
    pdf_file = Path("data/papers").glob("*.pdf")
    pdf_file = next(pdf_file, None)

    if pdf_file is None:
        print("No PDF found in data/papers")
    else:
        docs = load_single_pdf(str(pdf_file))
        print(f"Loaded: {pdf_file.name}")
        print(f"Pages loaded: {len(docs)}")

        for i, doc in enumerate(docs[:3]):
            print("\n" + "=" * 60)
            print(f"Page index: {i}")
            print(f"Metadata: {doc.metadata}")
            print(f"Preview: {doc.page_content[:500]}")