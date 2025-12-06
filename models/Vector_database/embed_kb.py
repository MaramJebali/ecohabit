import json
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np
import os

# -------------------------------
# Paths
# -------------------------------
kb_file = "kb_vector_ready/kb.json"
faiss_path = "models/vector_database/ecohabit_faiss.index"
os.makedirs(os.path.dirname(faiss_path), exist_ok=True)

# -------------------------------
# 1. Load KB
# -------------------------------
with open(kb_file, "r", encoding="utf-8") as f:
    kb = json.load(f)

# -------------------------------
# 2. Split text into overlapping chunks
# -------------------------------
def chunk_text(text, max_words=150, overlap=30):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i+max_words])
        chunks.append(chunk)
        i += max_words - overlap
    return chunks

documents = []
metadatas = []

for entry in kb:
    text = entry.get("text", "")
    heading = entry.get("heading", "")
    category = entry.get("category", "")
    source = entry.get("source", "")
    entry_id = entry.get("id")

    full_text = f"{heading}\n{text}".strip()  # full entry
    chunks = chunk_text(full_text, max_words=150, overlap=30)

    for idx, chunk in enumerate(chunks):
        documents.append(chunk)
        metadatas.append({
            "id": entry_id,
            "chunk_id": idx,
            "heading": heading,
            "category": category,
            "source": source,
            "text": chunk,        # chunk for embedding
            "full_text": full_text # full entry for display
        })

print(f"Total chunks to embed: {len(documents)}")

# -------------------------------
# 3. Embedding Model
# -------------------------------
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

print("Generating embeddings...")
embeddings = model.encode(documents, convert_to_numpy=True)
print("Embeddings generated:", embeddings.shape)

# Normalize for cosine similarity
faiss.normalize_L2(embeddings)

# -------------------------------
# 4. Build FAISS index
# -------------------------------
dim = embeddings.shape[1]
index = faiss.IndexFlatIP(dim)
index.add(embeddings)
print("FAISS index built with", index.ntotal, "vectors")

# -------------------------------
# 5. Save index + metadata
# -------------------------------
faiss.write_index(index, faiss_path)
meta_file = faiss_path.replace(".index", "_metadata.json")
with open(meta_file, "w", encoding="utf-8") as f:
    json.dump(metadatas, f, ensure_ascii=False, indent=2)

print("FAISS vector database created successfully!")
print("Index saved to:", faiss_path)
print("Metadata saved to:", meta_file)
