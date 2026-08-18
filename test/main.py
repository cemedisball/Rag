import psycopg2
import os
from pgvector.psycopg2 import register_vector
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv


OLLAMA_MODEL = "llama3.2"
load_dotenv()

# ==========================================
# 1. ตั้งค่าและเชื่อมต่อ Database
# ==========================================
print("⏳ กำลังโหลด AI Model...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2') 

# 2. เชื่อมต่อโดยดึงค่าจาก .env (ปลอดภัยกว่ามาก)
print(f"🔌 กำลังเชื่อมต่อ Database ที่ Port: {os.getenv('DB_PORT')}...")

# เชื่อมต่อ PostgreSQL (ตามที่เราตั้งใน Docker)
conn = psycopg2.connect(
    dbname=os.getenv('DB_NAME'), 
    user=os.getenv('DB_USER'), 
    password=os.getenv('DB_PASSWORD'), 
    host=os.getenv('DB_HOST'), 
    port=os.getenv('DB_PORT')
)

# --- [จุดที่แก้ไข] ---
# 1. สร้าง Cursor ก่อน
cur = conn.cursor()

# 2. สั่งสร้าง Extension ใน Database ให้เสร็จก่อน!
cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
conn.commit() # ยืนยันการสร้าง

# 3. พอ Database รู้จัก vector แล้ว ค่อยสั่ง register ใน Python
register_vector(conn)

# ---------------------

# สร้างตารางใหม่ (ลบของเก่าทิ้งก่อนเพื่อความชัวร์)
cur.execute("DROP TABLE IF EXISTS items")
cur.execute("""
    CREATE TABLE items (
        id bigserial PRIMARY KEY,
        category text,
        content text,
        embedding vector(384)
    )
""")
print("✅ เชื่อมต่อ DB และสร้างตารางเสร็จแล้ว")

# ==========================================
# 2. เตรียมข้อมูล + ให้ AI แปลงเป็นตัวเลข
# ==========================================
print("\n🚀 กำลังแปลงข้อมูลและบันทึก...")

# ข้อมูลตัวอย่าง (สินค้า + ความรู้ทั่วไป)
raw_data = [
    {"cat": "สินค้า", "text": "พัดลมตั้งโต๊ะ ยี่ห้อ Hatari"},
    {"cat": "สินค้า", "text": "เครื่องปรับอากาศ Inverter ประหยัดไฟ"},
    {"cat": "สินค้า", "text": "พัดลมระบายอากาศ ติดผนัง"},
    {"cat": "สินค้า", "text": "ไดร์เป่าผม ลมแรง แห้งไว"},
    {"cat": "สินค้า", "text": "สว่านไฟฟ้า เจาะปูนได้"},
    {"cat": "ความรู้", "text": "ประเทศไทยแบ่งการปกครองออกเป็น 77 จังหวัด"},
    {"cat": "ความรู้", "text": "กรุงเทพมหานครเป็นเมืองหลวงของไทย"},
    {"cat": "ความรู้", "text": "ภาคเหนือมีภูเขาสูงและอากาศหนาวเย็น"},
]

for item in raw_data:
    # จุดสำคัญ: แปลงข้อความ -> Vector (384 ตัวเลข)
    vector = model.encode(item["text"])
    
    # บันทึกลง Database
    cur.execute(
        "INSERT INTO items (category, content, embedding) VALUES (%s, %s, %s)",
        (item["cat"], item["text"], vector)
    )

conn.commit()
print(f"✅ บันทึกข้อมูลเรียบร้อย {len(raw_data)} รายการ")

# ==========================================
# 3. ฟังก์ชันค้นหา (Search Engine)
# ==========================================
def search(query_text):
    print(f"\n---------------------------------------------")
    print(f"🔍 โจทย์ค้นหา: '{query_text}'")
    
    # แปลงคำค้นของ User -> Vector
    query_vector = model.encode(query_text)
    
    # Query หาตัวที่ใกล้ที่สุด (ใช้ Operator <=> )
    cur.execute("""
        SELECT content, category, (embedding <=> %s) as distance
        FROM items
        ORDER BY distance ASC
        LIMIT 3
    """, (query_vector,))
    
    results = cur.fetchall()
    for row in results:
        content, category, distance = row
        # แปลง Distance เป็น % ความเหมือน (สูตรคร่าวๆ)
        similarity = (1 - distance) * 100 
        print(f"   >> พบ: {content} \n      (หมวด: {category} | ความเหมือน: {similarity:.2f}%)")

# ==========================================
# 4. ทดสอบค้นหาจริง
# ==========================================

# ลองค้นหาสิ่งที่เกี่ยวกับ "ลมเย็น" (โดยไม่พิมพ์คำว่าพัดลม)
search("อยากได้อะไรที่เป่าลมเย็นๆ")

# ลองค้นหาความรู้
search("ไทยมีกี่จังหวัด")

# ปิดการเชื่อมต่อ
cur.close()
conn.close()