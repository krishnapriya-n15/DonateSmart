import sqlite3
import os
import chromadb
from sentence_transformers import SentenceTransformer

# Database location
DB_NAME = "data/donate_smart.db"

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Create persistent vector database
client = chromadb.PersistentClient(
    path="data/chroma_db"
)

collection = client.get_or_create_collection(
    name="donation_centres"
)


def get_documents():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            centres.id,
            centres.name,
            centres.location,
            centres.accepted_items,
            centres.quantity_limit,
            inventory.item_name,
            inventory.quantity,
            inventory.required_quantity
        FROM centres
        JOIN inventory
        ON centres.id = inventory.centre_id
    """)

    records = cursor.fetchall()
    conn.close()

    documents = []
    ids = []

    for record in records:

        centre_id, name, location, accepted, limit, item, quantity, required = record

        text = (
            f"Centre: {name}. "
            f"Location: {location}. "
            f"Accepted items: {accepted}. "
            f"Quantity limit: {limit}. "
            f"Item: {item}. "
            f"Available quantity: {quantity}. "
            f"Required quantity: {required}."
        )

        documents.append(text)
        ids.append(f"centre_{centre_id}_{item}")

    return ids, documents


def build_vector_store():

    ids, documents = get_documents()

    embeddings = model.encode(documents).tolist()

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings
    )

    print("RAG vector database created successfully!")


def retrieve_context(question):

    if collection.count() == 0:
        build_vector_store()

    question_embedding = model.encode([question]).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(3, collection.count())
    )

    documents = results["documents"][0]

    return "\n".join(documents)


if __name__ == "__main__":

    build_vector_store()

    question = "Which centre needs books?"

    print("\nRetrieved Information:")
    print(retrieve_context(question))