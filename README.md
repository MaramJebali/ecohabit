# 🌿 EcoHabit AI — The Lazy PC Saver

Ever wondered how much energy your laptop wastes while you binge-watch videos or let Chrome run a million tabs? EcoHabit AI has your back! It’s a system metrics collector + AI advisor that tells you exactly how your PC behaves, how much energy it consumes, and gives tips to reduce waste — all in a fun, interactive dashboard.

---

## 📂 Folder Structure

ecoHabit/
├─ collector/ # System metrics collector
│ ├─ cpu_gpu.py # CPU, RAM, GPU usage and power draw
│ ├─ battery.py # Battery stats and 24h history
│ ├─ processes.py # Top CPU/memory processes
│ ├─ screen.py # Screen brightness info
│ ├─ temp_fan.py # CPU/GPU temps and fan speeds (requires OpenHardwareMonitor)
│ ├─ network.py # Network usage stats
│ └─ system_collector.py # Combines all metrics into a single JSON output
│
├── dashboard.py # Streamlit dashboard + Gradio AI chatbot
│
├─ api/ # FastAPI server for metrics & AI
│ ├─ main.py # API endpoints: /metrics, /recommendations, /chat ,  Helper functions for metrics aggregation and AI calls
│ 
│
├─ kb_vector_ready/ # Knowledge Base for AI / RAG
│ ├─ combined_kb.json # Raw JSON from PDF parsing
│ └─ ckb.json # Structured semantic chunks (ready for embeddings)
│
├─ requirements.txt # All Python dependencies
├─ README.md # This file
└─ logo.png # Project logo for dashboard

yaml

---

## 🌿 What We Did — Step by Step

### 1️⃣ Collector Scripts (collector/)

We built Python scripts that grab every useful metric your PC can provide:

| Script                  | Metrics Collected                                   | Fun Explanation                         |
|-------------------------|----------------------------------------------------|----------------------------------------|
| cpu_gpu.py               | CPU %, cores, frequency, RAM usage, GPU load, VRAM usage | Who’s hogging your CPU? Let’s find out. |
| battery.py               | Battery %, charging status, seconds left, 24h history | Because battery is life, literally.    |
| processes.py             | Top processes by CPU & memory                     | Chrome tabs are probably winning.      |
| screen.py                | Screen brightness %                                | Bright screens = bright energy bills. |
| temp_fan.py              | CPU/GPU temps, fan speeds                          | Hot laptop = hot energy waste.         |
| network.py               | Bytes sent/received                                | Your Netflix binge is expensive.       |
| system_collector.py      | Aggregates all the above into one JSON           | Makes your life easier.                |

---

### 2️⃣ Backend API (backend/)

We created a FastAPI backend to serve metrics and AI-powered recommendations:

*Endpoints:*

- /metrics → Returns the latest PC metrics  
- /recommendations → Energy-saving tips based on your metrics  
- /chat → Ask EcoHabit AI any question about your laptop energy habits  

Purpose: Separates metric collection from the front-end, making the system modular and scalable.

---

### 3️⃣ Dashboard (dashboard/)

We designed a Streamlit dashboard with professional styling + charts + AI chatbot:

- *Metrics Overview:* CPU, RAM, GPU, battery, network usage  
- *Charts:* Battery over time, top heavy processes  
- *AI Recommendations:* Practical tips to save energy  
- *Chatbot:* Ask EcoHabit AI for personalized advice  
- *Styling:* Custom CSS for a polished, modern look  

---

### 4️⃣ Knowledge Base (kb_vector_ready/)

To power the AI (RAG / recommendations), we built a Knowledge Base:

- Extracted content from PDFs on green algorithms and PC energy consumption  
- Structured JSON for AI embedding and semantic search  
- Ready to be used with sentence-transformers + FAISS for RAG queries  

---
