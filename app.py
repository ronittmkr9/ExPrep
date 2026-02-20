from fastapi import FastAPI, UploadFile, File
import json
import pickle
import faiss
from sentence_transformers import SentenceTransformer
from utils.prompt import generate_prompt
from groq import Groq
import os
import chardet
import numpy as np
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv() 

# --- Groq Client ---
client = Groq(api_key=os.getenv("API_KEY"))

# --- FastAPI App ---
app = FastAPI()

# --- Config ---
UPLOAD_FOLDER = "uploads"
K = 5           # number of nearest neighbors
DIM = 384       # embedding dimension for all-MiniLM-L6-v2

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load embedding model
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

# Load FAISS index and chunks
index = faiss.read_index("data/docs.index")
with open("data/chunks.pkl", "rb") as f:
    chunks = pickle.load(f)

if index.d != DIM:
    raise RuntimeError(f"Index dimension {index.d} does not match model ({DIM})")

print(f"Loaded index with {index.ntotal} vectors, dim={index.d}")

# ----------------------------------------------------------------

def extract_relevant_text_from_document(raw_text: str, max_chars=1200) -> str:
    """Quick fallback: take beginning + try to make a descriptive query"""
    text = raw_text.strip()
    if len(text) > max_chars:
        text = text[:max_chars] + " …"
    return text

@app.post("/generate-questions/")
async def generate_questions(file: UploadFile = File(...)):
    # Read file content
    content_bytes = await file.read()

    # Detect encoding
    detected = chardet.detect(content_bytes)
    encoding = detected["encoding"] or "utf-8"
    text = content_bytes.decode(encoding, errors="replace")

    # Prepare query
    query_text = extract_relevant_text_from_document(text)

    # Embed query
    query_vec = embed_model.encode(
        query_text,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    if query_vec.ndim == 1:
        query_vec = query_vec.reshape(1, -1)

    if query_vec.shape[1] != index.d:
        return {"error": f"Dimension mismatch: query={query_vec.shape[1]}, index={index.d}"}

    # FAISS search
    if isinstance(index, faiss.IndexFlatIP):
        distances, indices = index.search(query_vec, K)
    else:
        distances, indices = index.search(query_vec, K)

    relevant_chunks = [chunks[i] for i in indices[0] if i < len(chunks)]
    if not relevant_chunks:
        return {"error": "No relevant chunks found in the knowledge base."}

    merged_text = "\n\n".join(relevant_chunks)

    # Generate prompt for LLM
    prompt = generate_prompt(merged_text)

    # --- Groq call ---
    try:
        chat_completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",   # Or whichever Groq model you want
            messages=[
                {"role": "system", "content": "You generate exam questions in JSON format only."},
                {"role": "user", "content": prompt}
            ]
        )
        llm_output = chat_completion.choices[0].message.content
    except Exception as e:
        return {"error": f"LLM call failed: {str(e)}"}

    # --- Parse questions ---
    all_questions = {
        "short_questions": [],
        "long_questions": [],
        "viva_questions": [],
        "mcqs": []
    }

    try:
        data = json.loads(llm_output)
        for key in all_questions:
            if key in data and isinstance(data[key], list):
                all_questions[key].extend(data[key])
    except json.JSONDecodeError:
        all_questions["short_questions"].append({"raw": llm_output})

    # --- Normalize MCQs ---
    for mcq in all_questions["mcqs"]:
        mcq.setdefault("question", "Question missing")
        mcq.setdefault("options", [])
        mcq.setdefault("answer", "")
        mcq.setdefault("difficulty", "Medium")
        mcq.setdefault("topic", "General")

        if (
            not isinstance(mcq["options"], list)
            or len(mcq["options"]) < 3
            or all(opt.strip().upper() in ["A", "B", "C", "D"] for opt in mcq["options"])
        ):
            correct_answer = mcq["answer"] or "Correct Answer"
            mcq["options"] = [
                correct_answer,
                "Incorrect Option 1",
                "Incorrect Option 2",
                "Incorrect Option 3"
            ]
    print("LLM output:", llm_output)
    return all_questions

# --- CORS Middleware for React frontend ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite / React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
