from pathlib import Path
import subprocess
import sys
import re


BASE_DIR = Path(__file__).resolve().parent.parent
PAPERS_DIR = BASE_DIR / "data" / "papers"
PAPERS_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(filename: str) -> str:
    """
    Make uploaded filename safe for saving.
    """
    name = Path(filename).name
    name = re.sub(r"[^A-Za-z0-9_.\- ]+", "_", name)
    return name.strip()


def save_pdf_to_database(uploaded_file):
    """
    Saves uploaded PDF into data/papers so it becomes part of the main database.
    Works with Streamlit uploaded_file.
    """
    if uploaded_file is None:
        raise ValueError("No file uploaded.")

    if not uploaded_file.name.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    filename = safe_filename(uploaded_file.name)
    target_path = PAPERS_DIR / filename

    # If file already exists, overwrite it intentionally so the latest version is used.
    with open(target_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return target_path


def rebuild_main_index():
    """
    Rebuilds FAISS index using all PDFs in data/papers.
    Calls index_store.py with the current Python executable.
    """
    index_script = BASE_DIR / "src" / "index_store.py"

    if not index_script.exists():
        raise FileNotFoundError(f"index_store.py not found at: {index_script}")

    result = subprocess.run(
        [sys.executable, str(index_script)],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "FAISS index rebuild failed.\n\n"
            f"STDOUT:\n{result.stdout}\n\n"
            f"STDERR:\n{result.stderr}"
        )

    return result.stdout


def add_uploaded_pdf_to_database(uploaded_file):
    saved_path = save_pdf_to_database(uploaded_file)
    rebuild_output = rebuild_main_index()

    return {
        "file_name": saved_path.name,
        "saved_path": str(saved_path),
        "rebuild_output": rebuild_output,
    }