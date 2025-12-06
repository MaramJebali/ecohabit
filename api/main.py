from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json

# -------------------------
# Import agent and system collector
# -------------------------
from collector.system_collector import collect_all_metrics, OUTPUT_FILE
from models.recom_agent import generate_recommendations, answer_question_with_context

# -------------------------
# Create FastAPI app
# -------------------------
app = FastAPI(
    title="ecoHabit AI API",
    description="Backend API for ecoHabit AI Dashboard and Chatbot",
    version="1.0.0"
)

# Allow cross-origin calls (for Streamlit frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your domain for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# Pydantic models
# -------------------------
class ChatRequest(BaseModel):
    question: str

# -------------------------
# Helper to safely read metrics JSON
# -------------------------
def read_metrics_file():
    if not os.path.exists(OUTPUT_FILE):
        collect_all_metrics()

    try:
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            metrics = json.load(f)
        return metrics
    except Exception as e:
        return {"error": str(e)}

# -------------------------
# API routes
# -------------------------

@app.get("/metrics")
def get_metrics():
    """
    Return latest system metrics. If none exist, trigger collection.
    """
    metrics = read_metrics_file()
    if "error" in metrics:
        return {"status": "error", "message": metrics["error"]}
    return {"status": "success", "metrics": metrics}


@app.get("/recommendations")
def get_recommendations():
    """
    Return latest recommendations + AI tips based on current metrics
    """
    try:
        rec_data = generate_recommendations()
        return {"status": "success", "data": rec_data}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/chat")
def chat_with_agent(request: ChatRequest):
    """
    Ask a question to EcoHabit AI chatbot
    """
    try:
        response = answer_question_with_context(request.question)
        return {"status": "success", "response": response}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/")
def root():
    return {"message": "ecoHabit AI API is running. Use /metrics, /recommendations, /chat"}
