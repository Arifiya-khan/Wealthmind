"""
rag/vectorstore.py
Builds and queries a ChromaDB vectorstore from transaction chunks.
Uses Google Gemini embeddings (free tier).
"""

import os
from typing import List
from dotenv import load_dotenv

from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.schema import Document

load_dotenv()


def _get_embeddings():
    embedding_model = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")
    return GoogleGenerativeAIEmbeddings(
        model=embedding_model,
        task_type="retrieval_document"
    )


def build_vectorstore(chunks: List[str], metadata_list: List[dict] = None) -> Chroma:
    """
    Embed transaction text chunks and store in ChromaDB.
    Returns the vectorstore object.
    """
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

    embeddings = _get_embeddings()

    docs = []
    for i, chunk in enumerate(chunks):
        meta = metadata_list[i] if metadata_list and i < len(metadata_list) else {"chunk_index": i}
        docs.append(Document(page_content=chunk, metadata=meta))

    vectorstore = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=persist_dir,
        collection_name="transactions",
    )

    print(f"[RAG] Stored {len(docs)} chunks in ChromaDB at '{persist_dir}'")
    return vectorstore


def load_vectorstore() -> Chroma:
    """Load an existing ChromaDB vectorstore from disk."""
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

    embeddings = _get_embeddings()
    vectorstore = Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings,
        collection_name="transactions",
    )
    print(f"[RAG] Loaded vectorstore from '{persist_dir}'")
    return vectorstore


def get_retriever(vectorstore: Chroma, k: int = 5):
    """Return a retriever that fetches top-k relevant chunks."""
    return vectorstore.as_retriever(search_kwargs={"k": k})