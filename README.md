# DocChat — Chat with your PDF

Upload any PDF and have a conversation with it. Answers are grounded in the document with page-level source citations. Runs fully locally — no API keys, no data leaving your machine.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=flat)
![Ollama](https://img.shields.io/badge/Ollama-local-black?style=flat)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B?style=flat&logo=streamlit&logoColor=white)

---

## What it does

You drop in a PDF — a research paper, a contract, a textbook, your resume — and ask it questions in plain English. The app finds the most relevant sections and uses a local LLM to answer from them, citing the exact pages it drew from.

```
You:      What are the main contributions of this paper?
DocChat:  The paper makes three main contributions... [Page 2, Page 7]

You:      What dataset did they evaluate on?
DocChat:  They evaluated on the ImageNet benchmark... [Page 5]
```

---

## Stack

| Layer | Tool | Why |
|---|---|---|
| UI | Streamlit | Fast to build, looks clean |
| LLM | LLaMA 3.2 via Ollama | Free, local, no API key |
| Embeddings | nomic-embed-text via Ollama | Best open-source embedding model |
| Vector store | ChromaDB | Runs locally, zero config |
| Orchestration | LangChain | Industry standard RAG tooling |

---

## Setup

### 1. Install Ollama

```bash
brew install ollama
```

Or download the Mac app from [ollama.com](https://ollama.com/download/mac).

### 2. Pull the models

```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

### 3. Clone and install dependencies

```bash
cd pdf_rag
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Run

Open two terminal tabs:

**Tab 1 — keep Ollama running:**
```bash
ollama serve
```

**Tab 2 — start the app:**
```bash
source .venv/bin/activate
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501).

---

## How it works

```
PDF
 │
 ▼
PyPDFLoader          — extracts text page by page
 │
 ▼
RecursiveCharacterTextSplitter  — splits into 1000-token chunks, 200 overlap
 │
 ▼
nomic-embed-text     — embeds each chunk into a vector
 │
 ▼
ChromaDB             — stores vectors locally on disk
 │
 ▼
           ┌─── User asks a question
           │
           ▼
    MMR Retrieval    — fetches top-5 most relevant + diverse chunks
           │
           ▼
    LLaMA 3.2        — answers using only the retrieved context
           │
           ▼
    Answer + page citations
```

**Chunking strategy:** `RecursiveCharacterTextSplitter` splits on paragraph breaks first, then newlines, then sentences. This keeps semantically related text together rather than cutting mid-sentence. 200-token overlap ensures context isn't lost at chunk boundaries.

**MMR retrieval:** Maximal Marginal Relevance fetches 20 candidate chunks then picks the 5 that are most relevant *and* most diverse from each other. This avoids returning 5 near-identical chunks when the answer spans multiple sections.

---

## Project structure

```
pdf_rag/
├── app.py           # Streamlit UI
├── rag.py           # RAG engine (ingest, retrieve, answer)
├── evaluate.py      # RAGAS evaluation script
├── requirements.txt
└── .env.example     # Not needed for local Ollama setup
```

---

## Evaluate with RAGAS

After the app is working, run RAGAS to measure quality:

```bash
python evaluate.py --pdf your_doc.pdf --questions questions.txt
```

`questions.txt` — one question per line. Optionally add a tab-separated ground truth answer:

```
What is the main thesis?
Who are the authors?	Jane Smith and John Doe
```

Outputs faithfulness and answer relevancy scores to `ragas_results.json`.

---

## What I'd improve next

- **Hybrid search** — combine dense vector search with BM25 keyword search for better recall on exact terms like names and numbers
- **Re-ranking** — add a cross-encoder re-ranker after initial retrieval to improve precision
- **Streaming** — stream the LLM response token-by-token for a snappier feel
- **Multi-PDF** — support multiple documents in separate ChromaDB collections
- **Chat history in context** — pass previous turns to the LLM so follow-up questions work better
