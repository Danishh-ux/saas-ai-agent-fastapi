"""Embed the support Q&A dataset and store it in ChromaDB.

Run from the backend folder:  python -m app.utils.ingest_data
"""
import csv

from app.tools.rag_search import BACKEND_DIR, get_collection, get_embedder

DATA_FILE = BACKEND_DIR / "data" / "support_data.csv"


def ingest_support_qa() -> None:
    try:
        with open(DATA_FILE, mode="r", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
    except FileNotFoundError:
        print(f"Could not find {DATA_FILE}. Add a CSV with question, answer and category columns.")
        return

    chunks = [
        f"Category: {row['category']}\nQuestion: {row['question']}\nOfficial Answer: {row['answer']}"
        for row in rows
    ]

    print("Loading embedding model... (this takes a moment the first time)")
    print(f"Generating vectors for {len(chunks)} Q&A pairs...")
    embeddings = get_embedder().encode(chunks).tolist()
    ids = [f"qa_{i}" for i in range(len(chunks))]

    # upsert makes the script safe to re-run without creating duplicates
    get_collection().upsert(documents=chunks, embeddings=embeddings, ids=ids)
    print(f"Ingested {len(chunks)} Q&A pairs into ChromaDB.")


if __name__ == "__main__":
    ingest_support_qa()
