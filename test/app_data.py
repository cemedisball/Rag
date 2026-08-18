import psycopg2
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

# 1. ตั้งค่าและโหลด Model
load_dotenv()
print("⏳ กำลังโหลด AI Model (สำหรับแปลงข้อมูลใหม่)...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2') 

# 2. เชื่อมต่อ Database
try:
    conn = psycopg2.connect(
        dbname=os.getenv('DB_NAME'), 
        user=os.getenv('DB_USER'), 
        password=os.getenv('DB_PASSWORD'), 
        host=os.getenv('DB_HOST'), 
        port=os.getenv('DB_PORT')
    )
    cur = conn.cursor()
    print("✅ เชื่อมต่อ Database สำเร็จ พร้อมเพิ่มข้อมูล!")
except Exception as e:
    print(f"❌ เชื่อมต่อไม่ได้: {e}")
    exit()

# 3. ลูปรับข้อมูลจากคุณ (Interactive Loop)
while True:
    print("\n" + "="*40)
    print("โหมดเพิ่มข้อมูล (พิมพ์ 'exit' เพื่อจบการทำงาน)")
    
    # รับหมวดหมู่
    category = input("📂 กรอกหมวดหมู่ (เช่น สินค้า/ความรู้): ")
    if category.lower() == 'exit':
        break
        
    # รับเนื้อหา
    content = input("📝 กรอกเนื้อหา: ")
    if content.lower() == 'exit':
        break
        
    if not content or not category:
        print("⚠️ ห้ามเว้นว่างนะครับ เอาใหม่ๆ")
        continue

    try:
        # 4. แปลงข้อความใหม่เป็น Vector
        print("   -> กำลังแปลงเป็น Vector...")
        vector = model.encode(content).tolist() # อย่าลืม .tolist()
        
        # 5. ยัดลง Database (INSERT)
        # สังเกตว่าเราไม่มี DROP TABLE แล้ว ข้อมูลเก่าจึงยังอยู่ครบ
        cur.execute(
            "INSERT INTO items (category, content, embedding) VALUES (%s, %s, %s)",
            (category, content, vector)
        )
        conn.commit() # ยืนยันการบันทึก
        print(f"✅ บันทึก '{content}' เรียบร้อย!")
        
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")

print("👋 ปิดการทำงาน")
cur.close()
conn.close()