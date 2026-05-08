import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

load_dotenv()

CHROMA_DIR = "./chroma_db"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

PROMPT = ChatPromptTemplate.from_template(
    """You are an assistant answering questions about a PDF document.
Use only the context below to answer. If the answer isn't in the context, say so.
Cite the page number(s) you drew from at the end of your answer.

Context:
{context}

Question: {question}

Answer:"""
)


def _format_docs(docs: list) -> str:
    return "\n\n".join(
        f"[Page {d.metadata.get('page', '?') + 1}] {d.page_content}" for d in docs
    )


class PDFChatEngine:
    def __init__(self, collection_name: str = "pdf_rag"):
        self.embeddings = OllamaEmbeddings(model="nomic-embed-text")
        self.llm = ChatOllama(model="llama3.2", temperature=0)
        self.collection_name = collection_name
        self.vectorstore: Chroma | None = None
        self.retriever = None
        self.chain = None

    def ingest(self, pdf_path: str) -> int:
        loader = PyPDFLoader(pdf_path)
        pages = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_documents(pages)

        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            collection_name=self.collection_name,
            persist_directory=CHROMA_DIR,
        )
        self._build_chain()
        return len(chunks)

    def load_existing(self) -> bool:
        db_path = Path(CHROMA_DIR)
        if not db_path.exists():
            return False
        self.vectorstore = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=CHROMA_DIR,
        )
        if self.vectorstore._collection.count() == 0:
            return False
        self._build_chain()
        return True

    def _build_chain(self):
        self.retriever = self.vectorstore.as_retriever(
            search_type="mmr",
            search_kwargs={"k": 5, "fetch_k": 20},
        )
        self.chain = (
            {"context": self.retriever | _format_docs, "question": RunnablePassthrough()}
            | PROMPT
            | self.llm
            | StrOutputParser()
        )

    def ask(self, question: str) -> tuple[str, list]:
        if self.chain is None:
            raise RuntimeError("No PDF ingested yet.")
        docs = self.retriever.invoke(question)
        answer = self.chain.invoke(question)
        sources = [
            {"page": d.metadata.get("page", 0) + 1, "snippet": d.page_content[:200]}
            for d in docs
        ]
        return answer, sources

    def reset(self):
        if self.vectorstore:
            self.vectorstore.delete_collection()
        self.vectorstore = None
        self.retriever = None
        self.chain = None
