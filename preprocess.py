import faiss
import pickle
from sentence_transformers import SentenceTransformer
import chardet
import os
import numpy as np
import PyPDF2

DATA_FOLDER = "data"
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)


def read_file(file_path):
    if file_path.endswith(".pdf"):
        # Read PDF
        text = ""
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    else:
        # Read normal text file with encoding detection
        with open(file_path, "rb") as f:
            raw_data = f.read()
            result = chardet.detect(raw_data)
            encoding = result["encoding"]
            print(f"Detected encoding: {encoding}")
        text = raw_data.decode(encoding)
        return text


def chunk_text(text, max_length=450):  # slightly smaller → safer margin for sentence-transformers
    words = text.split()
    chunks = []
    current = []
    current_len = 0

    for word in words:
        if current_len + len(word) + 1 > max_length:
            chunks.append(" ".join(current))
            current = [word]
            current_len = len(word)
        else:
            if current:
                current_len += 1
            current.append(word)
            current_len += len(word)

    if current:
        chunks.append(" ".join(current))

    return chunks

def preprocess_document(file_path):
    text = read_file(file_path)
    chunks = chunk_text(text)
    print(f"Created {len(chunks)} chunks")

    embed_model = SentenceTransformer("all-MiniLM-L6-v2")
    # normalize_embeddings=True + IndexFlatIP is usually better for semantic search
    embeddings = embed_model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    dim = embeddings.shape[1]
    print(f"Embedding dimension: {dim}")

    # Option A: simple L2 (what you had)
    # index = faiss.IndexFlatL2(dim)

    # Option B: better for normalized vectors (cosine similarity)
    index = faiss.IndexFlatIP(dim)
    faiss.normalize_L2(embeddings)           # just in case encode didn't normalize perfectly
    index.add(embeddings)

    faiss.write_index(index, os.path.join(DATA_FOLDER, "docs.index"))
    with open(os.path.join(DATA_FOLDER, "chunks.pkl"), "wb") as f:
        pickle.dump(chunks, f)

    print("Preprocessing completed. Index and chunks saved.")

if __name__ == "__main__":
    input_file = os.path.join(DATA_FOLDER, "myNotes.txt")
    if not os.path.exists(input_file):
        print(f"File not found: {input_file}")
    else:
        preprocess_document(input_file)