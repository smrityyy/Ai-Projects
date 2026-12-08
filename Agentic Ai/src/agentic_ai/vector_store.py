from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from .data_loader import load_incidents
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "chroma_db"
def create_vector_store():

    # Step 1: Fetch rows
    dataset = load_incidents()

    documents = []

    # Step 2: Prepare text and metadata
    for index, row in enumerate(dataset):

        text = (
            row["short_description"]
            + "\n"
            + row["description"]
        )

        metadata = {
            "resolution": row["resolution"],
            "category": row["category"],
            "assignment_group": row["assignment_group"],
            "urgency": row["urgency"],
            "impact": row["impact"],
        }

        document = Document(
            page_content=text,
            metadata=metadata
        )

        documents.append(document)

    # Step 3: Load embedding model
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Step 4: Embed and store in ChromaDB
    vector_db = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name="incident_tickets",
        persist_directory=str(DB_PATH),
        ids=[str(i) for i in range(len(documents))]
    )

    print(f"Stored {len(documents)} incidents in ChromaDB")

    return vector_db


if __name__ == "__main__":
    create_vector_store()