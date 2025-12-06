import os
import json
from datetime import datetime
from groq import Groq
import faiss
import numpy as np

# -----------------------------
# Configuration
# -----------------------------
METRICS_FILE = "data/system_metrics.json"
KB_FILE = "kb_vector_ready/kb.json"
FAISS_INDEX_FILE = "models/Vector_database/ecohabit_faiss.index"

# -----------------------------
# Initialize LLM
# -----------------------------
llm = Groq(api_key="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")

# -----------------------------
# In-memory short-term chat memory
# -----------------------------
chat_memory = []  # store last 3 messages

# -----------------------------
# Load KB
# -----------------------------
def load_kb():
    if os.path.exists(KB_FILE):
        with open(KB_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []

kb_entries = load_kb()

# -----------------------------
# Load metrics
# -----------------------------
def load_metrics():
    if os.path.exists(METRICS_FILE):
        with open(METRICS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return None

# -----------------------------
# Simple threshold analysis
# -----------------------------
def simple_threshold_analysis(metrics):
    recs = []
    waste = 0

    cpu = metrics.get("cpu", {}).get("percent") or 0
    if cpu > 80:
        recs.append({"metric": "CPU", "issue": "High CPU usage",
                     "tip": "Close unused programs or heavy apps."})
        waste += (cpu - 80) * 0.5

    ram = metrics.get("ram", {}).get("percent") or 0
    if ram > 80:
        recs.append({"metric": "RAM", "issue": "High RAM usage",
                     "tip": "Restart heavy applications to free memory."})
        waste += (ram - 80) * 0.3

    battery = metrics.get("battery", {}).get("current", {}).get("percent")
    if battery is not None and battery < 20:
        recs.append({"metric": "Battery", "issue": "Low battery",
                     "tip": "Plug charger soon to avoid shutdown and battery stress."})

    heavy = metrics.get("heavy_processes", [])
    for p in heavy:
        name = p.get("name", "unknown")
        cpu_p = p.get("cpu_percent", 0)
        recs.append({"metric": f"Process: {name}",
                     "issue": f"Consumes CPU {cpu_p}%",
                     "tip": f"Consider closing '{name}' if not needed."})
        waste += cpu_p * 0.4

    return recs, waste

# -----------------------------
# LLM judge recommendations
# -----------------------------
def llm_judge_recommendations(recommendations, metrics):
    prompt = f"""
You are EcoHabit AI, a bilingual (English + French) energy assistant. 
Evaluate each recommendation:
1. Is it relevant and safe?
2. Suggest improved phrasing (English + French) if needed.
Metrics: {json.dumps(metrics)}
Recommendations: {json.dumps(recommendations)}
Respond in JSON array with keys plus 'judged': true/false, 'improved_tip'.
"""
    try:
        resp = llm.chat.completions.create(
            messages=[
                {"role": "system", "content": "Bilingual eco-friendly recommendation judge."},
                {"role": "user", "content": prompt}
            ],
            model="llama3-8b-8192"
        )
        judged_recs = json.loads(resp.choices[0].message.content)
    except:
        # fallback if LLM fails
        judged_recs = [
            {"metric": r["metric"], "issue": r["issue"], "tip": r["tip"],
             "judged": True, "improved_tip": r["tip"]} for r in recommendations
        ]
    return judged_recs

# -----------------------------
# Generate recommendations
# -----------------------------
def generate_recommendations():
    metrics = load_metrics()
    if metrics is None:
        return {"error": "No metrics collected yet."}

    recs, waste_score = simple_threshold_analysis(metrics)
    judged_recs = llm_judge_recommendations(recs, metrics)

    # Additional AI tips
    prompt_tips = f"""
Given the laptop metrics {json.dumps(metrics)}, provide 3–5 concise eco-friendly energy saving tips.
Include English and French sentences. Be friendly, clear, and actionable.
"""
    try:
        resp = llm.chat.completions.create(
            messages=[
                {"role": "system", "content": "Bilingual eco-friendly assistant."},
                {"role": "user", "content": prompt_tips}
            ],
            model="llama3-8b-8192"
        )
        ai_tips = resp.choices[0].message.content.strip()
    except:
        ai_tips = "No AI tips available right now."

    return {"recommendations": judged_recs, "waste_score": waste_score, "ai_tips": ai_tips}

# -----------------------------
# Load FAISS index
# -----------------------------
faiss_index = None
faiss_kb_texts = []

def load_faiss_index():
    global faiss_index, faiss_kb_texts
    if os.path.exists(FAISS_INDEX_FILE):
        faiss_index = faiss.read_index(FAISS_INDEX_FILE)
        # Load KB texts for mapping
        if os.path.exists(KB_FILE):
            with open(KB_FILE, encoding="utf-8") as f:
                faiss_kb_texts = json.load(f)
    else:
        faiss_index = None
        faiss_kb_texts = []

load_faiss_index()

# -----------------------------
# Semantic retrieval via FAISS
# -----------------------------
def retrieve_from_kb(query, top_k=3):
    if not faiss_index or not faiss_kb_texts:
        return ["KB empty"]

    try:
        from sentence_transformers import SentenceTransformer
        embed_model = SentenceTransformer('all-MiniLM-L6-v2')
        query_vec = embed_model.encode([query]).astype("float32")
        distances, indices = faiss_index.search(query_vec, top_k)
        results = [faiss_kb_texts[i] for i in indices[0] if i < len(faiss_kb_texts)]
        return results
    except Exception as e:
        print(f"FAISS retrieval error: {e}")
        return faiss_kb_texts[:top_k]

# -----------------------------
# Chatbot with memory
# -----------------------------
def answer_question_with_context(user_query):
    global chat_memory
    metrics = load_metrics() or {}
    kb_context = retrieve_from_kb(user_query)

    chat_memory.append({"role": "user", "content": user_query})
    chat_memory = chat_memory[-3:]

    context_prompt = f"""
You are EcoHabit AI (English + French), energy-saving assistant.
Laptop metrics: {json.dumps(metrics)}
KB context: {json.dumps(kb_context)}
Previous conversation (last 3 messages): {json.dumps(chat_memory)}
User: {user_query}
Answer in friendly tone with actionable advice (English + French).
"""

    try:
        resp = llm.chat.completions.create(
            messages=[
                {"role": "system", "content": "Bilingual eco-friendly AI assistant, consider metrics, KB, and short memory."},
                {"role": "user", "content": context_prompt}
            ],
            model="llama3-8b-8192"
        )
        answer = resp.choices[0].message.content.strip()
    except:
        answer = "Unable to generate answer at this time."

    chat_memory.append({"role": "assistant", "content": answer})
    chat_memory = chat_memory[-3:]
    return answer
