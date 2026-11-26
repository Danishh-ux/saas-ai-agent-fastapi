"""Semantic search over the support knowledge base (ChromaDB + Sentence-Transformers)."""
from functools import lru_cache
from pathlib import Path

import chromadb

BACKEND_DIR = Path(__file__).resolve().parents[2]
CHROMA_PATH = BACKEND_DIR / "chroma_db"
COLLECTION_NAME = "knowledge_base"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
TOP_K = 3


@lru_cache(maxsize=1)
def get_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))
    return client.get_or_create_collection(name=COLLECTION_NAME)


@lru_cache(maxsize=1)
def get_embedder():
    # Imported lazily: loading the model is slow, so it happens once, on first use.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL)


def search_knowledge_base(query: str) -> str:
    """
    Searches the company knowledge base for relevant information.
    Call this tool whenever the user asks about support, ticket resolutions, policies, or specific data.

    Args:
        query: A short natural-language search query describing what the user needs.
    """
    query_embedding = get_embedder().encode([query]).tolist()
    results = get_collection().query(query_embeddings=query_embedding, n_results=TOP_K)

    if not results["documents"] or not results["documents"][0]:
        return "No relevant documentation found in the knowledge base."

    retrieved_text = "\n\n---\n\n".join(results["documents"][0])
    return f"Retrieved Knowledge Base Entries:\n{retrieved_text}"
