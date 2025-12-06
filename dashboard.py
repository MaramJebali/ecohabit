import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import requests
import json
import gradio as gr
from PIL import Image

# -------------------------
# Configuration
# -------------------------
API_BASE = "http://127.0.0.1:8000"  # FastAPI backend

st.set_page_config(
    page_title="ecoHabit AI Dashboard",
    page_icon="logo1.png",  # Logo file
    layout="wide"
)

# Load and resize logo
try:
    logo_img = Image.open("logo.png")
    st.sidebar.image(logo_img, use_column_width=True)
except:
    st.sidebar.write("Logo not found")

# -------------------------
# Custom CSS for styling
# -------------------------
st.markdown("""
<style>
body {background-color: #f5f7fa; color: #1e1e2f; font-family: 'Segoe UI', sans-serif;}
h1, h2, h3 {color: #2a9d8f; font-weight: 700;}
.css-1v0mbdj {background-color: #ffffff; border-radius: 15px; padding: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin-bottom: 20px;}
span[data-testid="stMetricValue"] {color: #264653; font-size: 28px; font-weight: bold;}
.stInfo {background-color: #e0f7e9 !important; border-left: 5px solid #2a9d8f !important; border-radius: 10px; padding: 10px; margin-bottom: 10px;}
.stInfo.red {background-color: #ffe5e5 !important; border-left: 5px solid #e63946 !important;}
</style>
""", unsafe_allow_html=True)

# -------------------------
# Sidebar / Connect Laptop
# -------------------------
if "connected" not in st.session_state:
    st.session_state.connected = False

def connect_laptop():
    st.session_state.connected = True
    st.success("Laptop connected! Metrics collection started on backend.")

with st.sidebar:
    st.header("Control Panel")
    if not st.session_state.connected:
        if st.button("Connect Laptop"):
            connect_laptop()
    st.write("Metrics are updated by the backend every 10 minutes.")

# -------------------------
# Helper functions for API
# -------------------------
def fetch_metrics():
    try:
        resp = requests.get(f"{API_BASE}/metrics")
        data = resp.json()
        if data.get("status") == "success":
            return data.get("metrics", {})
    except Exception as e:
        st.error(f"Error fetching metrics: {e}")
    return {}

def fetch_recommendations():
    try:
        resp = requests.get(f"{API_BASE}/recommendations")
        data = resp.json()
        if data.get("status") == "success":
            return data.get("data", {})
    except Exception as e:
        st.error(f"Error fetching recommendations: {e}")
    return {"recommendations": [], "waste_score": 0, "ai_tips": ""}

# -------------------------
# Metrics Display
# -------------------------
st.subheader("System Metrics Overview")
metrics = fetch_metrics()

if metrics:
    col1, col2, col3 = st.columns(3)
    cpu_percent = metrics.get("cpu", {}).get("percent") or 0
    ram_percent = metrics.get("ram", {}).get("percent") or 0
    gpu_percent = metrics.get("gpu", {}).get("percent") or 0

    col1.metric("CPU Usage %", f"{cpu_percent}%")
    col2.metric("RAM Usage %", f"{ram_percent}%")
    col3.metric("GPU Usage %", f"{gpu_percent}%")

    # Battery info
    st.write("### Battery")
    battery_current = metrics.get("battery", {}).get("current", {})
    st.metric("Battery %", battery_current.get("percent", "N/A"))

    battery_history = metrics.get("battery", {}).get("history_24h", [])
    if battery_history:
        df_battery = pd.DataFrame(battery_history)
        df_battery["timestamp"] = pd.to_datetime(df_battery["timestamp"])
        st.line_chart(df_battery.set_index("timestamp")["percent"])

    # Heavy processes
    st.write("### Heavy Processes (Top 10)")
    heavy = metrics.get("heavy_processes", [])
    if heavy:
        df_proc = pd.DataFrame(heavy)
        st.dataframe(df_proc[["name","cpu_percent","memory_percent"]])

else:
    st.warning("No metrics collected yet. Please connect your laptop or wait for backend updates.")

# -------------------------
# Recommendations
# -------------------------
st.subheader("Recommendations & Energy Tips")
rec_data = fetch_recommendations()
recs = rec_data.get("recommendations", [])
waste_score = rec_data.get("waste_score", 0)
ai_tips = rec_data.get("ai_tips", "")

st.metric("Estimated Energy Waste Score", f"{waste_score:.1f}")

for rec in recs:
    css_class = "red" if not rec.get("judged", True) else ""
    st.markdown(
        f"<div class='stInfo {css_class}'>**{rec.get('metric')}** - {rec.get('issue')}<br>{rec.get('improved_tip', rec.get('tip'))}</div>",
        unsafe_allow_html=True
    )

st.subheader("Additional AI Energy Saving Tips")
st.markdown(f"<div class='stInfo'>{ai_tips}</div>", unsafe_allow_html=True)

# -------------------------
# Gradio Chatbot
# -------------------------
st.subheader("Ask EcoHabit AI")

def chatbot_interface(user_input):
    try:
        resp = requests.post(f"{API_BASE}/chat", json={"question": user_input})
        data = resp.json()
        if data.get("status") == "success":
            return data.get("response", "No response from API.")
    except Exception as e:
        return f"Error contacting API: {e}"
    return "No response from API."

with st.container():
    gr.Interface(
        fn=chatbot_interface,
        inputs="text",
        outputs="text",
        title="EcoHabit AI Chatbot",
        description="Ask questions about energy saving, laptop metrics, and eco-friendly tips."
    ).render()
