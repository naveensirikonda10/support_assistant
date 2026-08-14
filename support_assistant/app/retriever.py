from sentence_transformers import SentenceTransformer
import chromadb
import os


# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Persistent ChromaDB
client = chromadb.PersistentClient(path="chromadb")

collection = client.get_or_create_collection(
    name="zepto-docs"
)


# Load documents only if they are not already stored
DOC_PATH = "docs"

existing = collection.get()

existing_ids = set(existing.get("ids", []))


for file in sorted(os.listdir(DOC_PATH)):

    if not file.endswith(".txt"):
        continue

    if file in existing_ids:
        continue

    file_path = os.path.join(DOC_PATH, file)

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as f:
        text = f.read()

    embedding = model.encode(text).tolist()

    collection.add(
        documents=[text],
        ids=[file],
        embeddings=[embedding],
    )


def retrieve(query: str):
    """
    Retrieve the top 3 most similar Zepto policy documents.
    """

    embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=3
    )

    return results