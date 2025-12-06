import json
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np

# -------------------------------
# Paths
# -------------------------------
faiss_path = "models/vector_database/ecohabit_faiss.index"
meta_file = "models/vector_database/ecohabit_faiss_metadata.json"

# -------------------------------
# Load FAISS index + metadata
# -------------------------------
index = faiss.read_index(faiss_path)

with open(meta_file, "r", encoding="utf-8") as f:
    metadatas = json.load(f)

# -------------------------------
# Load embedding model
# -------------------------------
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# -------------------------------
# Semantic search function
# -------------------------------
def semantic_search(query, top_k=5):
    query_vec = model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(query_vec)

    distances, indices = index.search(query_vec, top_k)
    
    results = []
    for i, idx in enumerate(indices[0]):
        meta = metadatas[idx]
        results.append({
            "score": float(distances[0][i]),
            "heading": meta.get("heading", ""),
            "category": meta.get("category", ""),
            "source": meta.get("source", ""),
            "text": meta.get("text", ""),       # relevant chunk
            "full_text": meta.get("full_text", "") # full entry
        })
    return results

# -------------------------------
# Test query
# -------------------------------
if __name__ == "__main__":
    query = "How to reduce energy consumption in households?"
    results = semantic_search(query, top_k=5)

    print("Top results:")
    for r in results:
        print("Score:", r["score"])
        print("Heading:", r["heading"])
        print("Category:", r["category"])
        print("Source:", r["source"])
        print("Text (chunk):", r["text"])
        print("Full text:", r["full_text"][:1000], "...")  # print first 300 chars
        print("-----")

