# Quill

Chat with any PDF using local LLMs. Ask questions, get answers with page-level source citations. No API keys. No data leaves your machine.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=flat)
![Ollama](https://img.shields.io/badge/Ollama-local-black?style=flat)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B?style=flat&logo=streamlit&logoColor=white)

---

## What it does

Drop in a PDF — a research paper, a contract, a textbook, your resume — and ask questions about it in plain English. Quill finds the most relevant sections and answers from them, citing the exact pages it drew from.

```
You:    What are the main contributions of this paper?
Quill:  The paper makes three main contributions... [Page 2, Page 7]

You:    What dataset did they evaluate on?
Quill:  They evaluated on the ImageNet benchmark... [Page 5]
```

---

## Stack

| Layer | Tool | Why |
|---|---|---|
| UI | Streamlit | Fast, clean, no frontend code needed |
| LLM | LLaMA 3.2 via Ollama | Free, runs locally, no API key |
| Embeddings | nomic-embed-text via Ollama | Best open-source embedding model |
| Vector store | ChromaDB | Local, zero config |
| Orchestration | LangChain | Industry standard RAG tooling |

---

## Run it locally

### 1. Install Ollama

```bash
brew install ollama
```

Or download the Mac app from [ollama.com](https://ollama.com/download/mac).

### 2. Pull the models (one time, a few minutes)

```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

### 3. Clone and install

```bash
git clone https://github.com/YOURUSERNAME/quill.git
cd quill
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Run

Open two terminal tabs:

**Tab 1 — keep Ollama running:**
```bash
ollama serve
```

**Tab 2 — start Quill:**
```bash
source .venv/bin/activate
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501), upload a PDF, and start asking questions.

---

## How it works

```
PDF
 │
 ▼
PyPDFLoader              extract text page by page
 │
 ▼
RecursiveCharacterTextSplitter   1000-token chunks, 200 overlap
 │
 ▼
nomic-embed-text         embed each chunk into a vector
 │
 ▼
ChromaDB                 store vectors locally on disk
 │
 ▼
        ┌── user asks a question
        ▼
  MMR Retrieval          top-5 most relevant + diverse chunks
        │
        ▼
  LLaMA 3.2             answer using only retrieved context
        │
        ▼
  Answer + page citations
```

**Chunking:** `RecursiveCharacterTextSplitter` splits on paragraph breaks first, then newlines, then sentences — keeping semantically related text together. 200-token overlap ensures nothing gets lost at chunk boundaries.

**MMR retrieval:** Maximal Marginal Relevance fetches 20 candidate chunks then returns the 5 that are most relevant *and* most diverse. Avoids returning 5 near-identical chunks when the answer spans multiple sections.

---

## Project structure

```
quill/
├── app.py           # Streamlit UI
├── rag.py           # RAG engine — ingest, retrieve, answer
├── evaluate.py      # RAGAS evaluation script
└── requirements.txt
```

---

## Evaluate with RAGAS

Measure answer quality after the app is working:

```bash
python evaluate.py --pdf your_doc.pdf --questions questions.txt
```

`questions.txt` — one question per line. Optionally tab-separate a ground truth answer:

```
What is the main thesis?
Who are the authors?	Jane Smith and John Doe
```

Scores faithfulness and answer relevancy, saves to `ragas_results.json`.

---

## What I'd improve next

- **Hybrid search** — combine dense vector search with BM25 for better recall on exact terms
- **Re-ranking** — cross-encoder re-ranker after retrieval to improve precision
- **Streaming** — stream LLM responses token by token for a snappier feel
- **Multi-PDF** — support multiple documents in separate ChromaDB collections
- **Chat history in context** — pass previous turns to the LLM so follow-up questions work better
