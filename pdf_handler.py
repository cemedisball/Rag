import fitz  # ต้องติดตั้งด้วยคำสั่ง: pip install pymupdf
import streamlit as st
from database import get_db_connection
from ai_engine import load_embedding_model
from qdrant_manager import save_vectors_to_qdrant

def split_text(text, chunk_size=500, overlap=50):
    """ฟังก์ชันตัดข้อความเป็นท่อนๆ (Chunks)"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += (chunk_size - overlap)
    return chunks

def process_and_save_pdf(uploaded_file):
    try:
        # 1. อ่านไฟล์ด้วย PyMuPDF (fitz)
        file_bytes = uploaded_file.read()  # <-- แก้คำผิดจาก file_byets เป็น file_bytes
        full_text = ""
        
        # เปิดไฟล์ PDF จาก bytes
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            full_text += page.get_text() + "\n"

        # Debug: เช็คดูว่าอ่านออกไหม
        print(f"--- อ่านไฟล์ {uploaded_file.name} ---")
        print(full_text[:200]) # โชว์ 200 ตัวอักษรแรก
        print("-----------------------------------")

        if not full_text.strip():
            return False, "อ่านไฟล์ได้แต่ไม่มีข้อความ (อาจเป็นไฟล์สแกนรูปภาพ?)"

        # 2. หั่นข้อความ (Chunking)
        chunks = split_text(full_text)
        
        # 3. เตรียม DB และ AI
        conn = get_db_connection()
        cur = conn.cursor()
        model = load_embedding_model()
        
        # สร้างตาราง Postgres (ถ้ายังไม่มี)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id SERIAL PRIMARY KEY,
                category TEXT,
                content TEXT
            )
        """)
        conn.commit()
        
        # 4. เริ่มบันทึก
        progress_text = "กำลังประมวลผล..."
        my_bar = st.progress(0, text=progress_text)
        total_chunks = len(chunks)
        filename = uploaded_file.name
        category = f"เอกสาร: {filename}"
        
        points_to_qdrant = []

        for i, chunk in enumerate(chunks):
            # A. แปลง Vector
            vector = model.encode(chunk).tolist()
            
            # B. บันทึก Postgres เพื่อเอา ID
            cur.execute(
                "INSERT INTO items (category, content) VALUES (%s, %s) RETURNING id",
                (category, chunk)
            )
            new_id = cur.fetchone()[0]
            
            # C. เตรียมข้อมูลสำหรับส่ง Qdrant (ใช้ ID เดียวกันกับ Postgres)
            points_to_qdrant.append({
                "id": new_id,
                "vector": vector,
                "payload": {"content": chunk, "category": category}
            })

            # อัปเดตหลอดโหลดหน้าเว็บ
            my_bar.progress(int(((i + 1) / total_chunks) * 100))

        # D. บันทึก Qdrant ทีเดียว (Batch Insert)
        save_vectors_to_qdrant(points_to_qdrant)

        conn.commit()
        cur.close()
        conn.close()
        my_bar.empty()
        
        return True, total_chunks
        
    except Exception as e:
        return False, str(e)