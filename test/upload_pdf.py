import psycopg2
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader  # <--- พระเอกคนใหม่ สำหรับอ่านไฟล์ PDF

# โหลดค่าต่างๆ
load_dotenv()

# ==========================================
# ส่วนที่ 1: ฟังก์ชันหั่นข้อความ (Chunking)
# ==========================================
def split_text(text, chunk_size=500, overlap=50):
    """
    ฟังก์ชันสำหรับซอยข้อความยาวๆ ให้เป็นชิ้นย่อยๆ
    chunk_size: ขนาดของแต่ละชิ้น (จำนวนตัวอักษร)
    overlap: จำนวนตัวอักษรที่ซ้อนทับกัน (เพื่อไม่ให้ใจความขาดตอน)
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        # ตัดข้อความออกมา 1 ชิ้น
        chunk = text[start:end]
        chunks.append(chunk)
        # ขยับไปข้างหน้า แต่ถอยหลังมานิดนึง (Overlap)
        start += (chunk_size - overlap)
    return chunks

# ==========================================
# ส่วนที่ 2: เริ่มทำงานหลัก
# ==========================================

# 1. เชื่อมต่อ Database และ Model
print("⏳ กำลังโหลด AI Model...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

conn = psycopg2.connect(
    dbname=os.getenv('DB_NAME'), 
    user=os.getenv('DB_USER'), 
    password=os.getenv('DB_PASSWORD'), 
    host=os.getenv('DB_HOST'), 
    port=os.getenv('DB_PORT')
)
cur = conn.cursor()

# 2. ระบุชื่อไฟล์ PDF ที่ต้องการอัปโหลด (วางไฟล์ไว้ที่เดียวกับโค้ดนะ)
pdf_filename = "CSProj003_059_037_บทที่_5_แก้ไข Format_2.pdf"  # <--- **แก้ชื่อไฟล์ตรงนี้**

try:
    print(f"\n📂 กำลังอ่านไฟล์: {pdf_filename}")
    
    # เปิดไฟล์ PDF ขึ้นมาอ่าน
    reader = PdfReader(pdf_filename)
    full_text = ""
    
    # วนลูปอ่านทีละหน้า แล้วเอามาต่อกัน
    for page in reader.pages:
        full_text += page.extract_text() + "\n"
        
    print(f"   - อ่านเจอทั้งหมด {len(full_text)} ตัวอักษร")

    # 3. หั่นข้อความ (Chunking)
    print("✂️ กำลังหั่นข้อมูลเป็นชิ้นย่อยๆ (Chunking)...")
    chunks = split_text(full_text, chunk_size=500, overlap=50)
    print(f"   - ได้ทั้งหมด {len(chunks)} ชิ้น")

    # 4. แปลงเป็น Vector และบันทึก
    print("🚀 กำลังแปลงเป็น Vector และบันทึกลง DB...")
    
    for i, chunk in enumerate(chunks):
        # แปลงเป็นตัวเลข
        vector = model.encode(chunk).tolist()
        
        # สร้างชื่อหมวดหมู่ตามชื่อไฟล์ (จะได้รู้ว่ามาจากไฟล์ไหน)
        category = f"เอกสาร: {pdf_filename}"
        
        # บันทึก
        cur.execute(
            "INSERT INTO items (category, content, embedding) VALUES (%s, %s, %s)",
            (category, chunk, vector)
        )
        # โชว์ความคืบหน้าทุกๆ 10 ชิ้น
        if (i+1) % 10 == 0:
            print(f"   - บันทึกแล้ว {i+1}/{len(chunks)} ชิ้น")

    conn.commit()
    print("\n✅ เสร็จสมบูรณ์! ข้อมูลพร้อมให้ค้นหาแล้วครับ")

except FileNotFoundError:
    print(f"❌ หาไฟล์ '{pdf_filename}' ไม่เจอครับ เช็คชื่อไฟล์ดีๆ นะ")
except Exception as e:
    print(f"❌ เกิดข้อผิดพลาด: {e}")

cur.close()
conn.close()