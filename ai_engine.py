import os
import requests
import json
import streamlit as st
from sentence_transformers import SentenceTransformer

# ตั้งค่า Model
OLLAMA_MODEL = "llama3.2:1b"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")

@st.cache_resource
def load_embedding_model():
    """โหลดโมเดลแปลงภาษาเป็นตัวเลข"""
    return SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

def get_embedding(text):
    """แปลงข้อความเดียวเป็น Vector"""
    model = load_embedding_model()
    return model.encode(text).tolist()

def query_ollama_stream(prompt):
    """ส่งข้อความหา Ollama แบบ Stream"""
    url = f"http://{OLLAMA_HOST}:11434/api/generate"
    payload = {
        "model": OLLAMA_MODEL, 
        "prompt": prompt, 
        "stream": True
    }
    try:
        with requests.post(url, json=payload, stream=True) as response:
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        body = json.loads(line)
                        if "response" in body:
                            yield body["response"]
            else:
                yield f"Error: {response.text}"
    except Exception as e:
        yield f"เชื่อมต่อ Ollama ไม่ได้: {e}"
