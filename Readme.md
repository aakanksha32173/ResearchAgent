Your README is already very good — we just need to **update it to match your final working system** (Ollama embeddings + remove sentence-transformers issues + make it submission-ready).

Below is a **clean, final, copy-paste README** 👇

---

# ✅ **FINAL UPDATED README.md**

````markdown
# Research Agent

A **Multi-Agent RAG (Retrieval-Augmented Generation) System** that answers questions using:

- 📄 Local research PDFs (FAISS vector search)
- 📂 Uploaded PDFs (dynamic indexing)
- 🌐 Web search (DuckDuckGo)
- 💬 General conversation (Ollama LLM)

Built using:
- LangChain
- FAISS
- Streamlit
- Ollama (LLM + embeddings)

---

# 🚀 Features

- Multi-agent architecture (Router + Retriever + Writer)
- PDF-based question answering with citations
- Upload new papers dynamically
- Web search fallback when local data is insufficient
- Fully local (no paid APIs required)

---

# ⚙️ Prerequisites

| Requirement | Notes |
|------------|------|
| Python | **3.10 / 3.11 ONLY (important)** |
| Ollama | Required for LLM + embeddings |
| RAM | ≥ 8 GB recommended |

---

# ⚠️ IMPORTANT

> ❗ Do NOT use Python 3.14 — it causes tokenizer errors  
> ✔ Use Python 3.10 or 3.11

---

# 🧱 Setup Instructions

## 1. Clone / Open Project

```bash
cd researchAgent
````

---

## 2. Create Virtual Environment

### macOS / Linux

```bash
python3.11 -m venv venv
source venv/bin/activate
```

### Windows

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

---

## 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 4. Install & Start Ollama

Download: [https://ollama.com/download](https://ollama.com/download)

Then:

```bash
ollama pull llama3
ollama pull nomic-embed-text
ollama serve
```

---

## 5. Add PDFs

```bash
mkdir -p data/papers
```

Place your PDFs inside:

```text
data/papers/
```

---

## 6. Build Vector Index

```bash
python src/index_store.py
```

This creates:

```text
faiss_index/
```

---

## 7. Run Application

```bash
streamlit run src/app.py
```

Open:

```text
http://localhost:8501
```

---

# 📂 Project Structure

```text
researchAgent/
├── data/
│   └── papers/
├── faiss_index/
├── src/
│   ├── app.py
│   ├── multiagent.py
│   ├── index_store.py
│   ├── retrieve.py
│   ├── upload_indexer.py
│   └── agents/
│       ├── router_agent.py
│       ├── retriever_agent.py
│       ├── writer_agent.py
│       └── web_search_agent.py
├── requirements.txt
└── README.md
```

---

# 🧠 Example Queries

## General Chat

```
how are you
```

## PDF-based Questions

```
Summarize the main contribution of neural network in ebpf xdp.pdf
```

## Author Extraction

```
Who are the authors of 978-3-031-57870-0_4.pdf?
```

## Comparison

```
Compare decision tree flow based ids.pdf and neural network in ebpf xdp.pdf
```

## Web Search

```
latest developments in eBPF security
```

## Uploaded Document

```
Summarize this document
```

---

# 🛠️ Troubleshooting

| Issue                 | Fix                             |
| --------------------- | ------------------------------- |
| Embedding error       | Use Python 3.11                 |
| Ollama not responding | Run `ollama serve`              |
| No answers from PDFs  | Run `python src/index_store.py` |
| Upload not working    | Check file is PDF               |
| Empty answers         | Ensure PDFs are indexed         |

---

# 🔁 Rebuild Index

After adding new PDFs:

```bash
python src/index_store.py
```

---

# 🎯 System Design

```text
User Query
   ↓
Router Agent
   ↓
Retriever Agent (FAISS / Web)
   ↓
Writer Agent (LLM Response)
```

---

# 👩‍💻 Author

**Aakanksha Trivedi**
Purdue University Northwest

---



