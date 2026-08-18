# import os
# import google.generativeai as genai
# from dotenv import load_dotenv
# from sentence_transformers import SentenceTransformer
# import streamlit as st

# # 1. โหลดค่า Key จากไฟล์ .env
# load_dotenv()
# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# # 2. ส่วน Embedding (ใช้ตัวเดิมในเครื่อง เพื่อความประหยัดและเร็วตอนค้นหา)
# @st.cache_resource
# def load_embedding_model():
#     """โหลดโมเดลแปลงภาษาเป็นตัวเลข"""
#     return SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# def get_embedding(text):
#     """แปลงข้อความเดียวเป็น Vector"""
#     model = load_embedding_model()
#     return model.encode(text).tolist()

# # 3. ส่วนคุยกับ AI (เปลี่ยนจาก Ollama เป็น Gemini)
# def query_gemini_stream(prompt):
#     """ส่งข้อความหา Google Gemini แบบ Stream"""
#     try:
#         # เลือกโมเดล Gemini 1.5 Flash (เร็วและฟรี)
#         model = genai.GenerativeModel('models/gemini-2.5-flash')        
#         # ส่งคำถาม
#         response = model.generate_content(prompt, stream=True)
        
#         # ส่งคำตอบกลับไปทีละท่อน
#         for chunk in response:
#             if chunk.text:
#                 yield chunk.text
                
#     except Exception as e:
#         yield f"เกิดข้อผิดพลาดกับ Gemini: {e} (เช็ค API Key หรือเน็ตดูนะครับ)"