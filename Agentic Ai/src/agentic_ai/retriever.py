from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "chroma_db"


def get_relevant_incidents(incident: str, k: int = 3):

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_db = Chroma(
        collection_name="incident_tickets",
        embedding_function=embeddings,
        persist_directory=str(DB_PATH)
    )

    results = vector_db.similarity_search(
        incident,
        k=k
    )

    return results

if __name__ == "__main__":
    print("Testing ChromaDB retrieval...")

    results = get_relevant_incidents(
        "Payment API returning 500 error",
        k=3
    )

    print(f"Retrieved {len(results)} incidents")

    for doc in results:
        print("\n--- Retrieved Incident ---")
        print(doc.page_content)
        print("Resolution:", doc.metadata["resolution"])