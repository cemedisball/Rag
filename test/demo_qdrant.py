from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
from sentence_transformers import SentenceTransformer

# 1. เชื่อมต่อ (Connect)
client = QdrantClient("localhost", port=6333)
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

collection_name = "my_knowledge_base"

# 2. สร้าง Collection (เหมือนสร้าง Table)
# ถ้ามีอยู่แล้วจะลบทิ้งแล้วสร้างใหม่ (recreate) เหมาะสำหรับตอนเทส
client.recreate_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
)
print(f"✅ สร้าง Collection '{collection_name}' เรียบร้อย")

# 3. เตรียมข้อมูลตัวอย่าง (Data)
docs = [
    {"id": 1, "text": "กุหลาบต้องการแสงแดดจัดและน้ำสม่ำเสมอ", "category": "พืช"},
    {"id": 2, "text": "AI คือปัญญาประดิษฐ์ที่เลียนแบบสมองมนุษย์", "category": "เทคโนโลยี"},
    {"id": 3, "text": "ต้นวาสนาดูแลรักษาง่าย ไม่ชอบแดดจัด", "category": "พืช"},
    {"id": 4, "text": "Python เป็นภาษาเขียนโปรแกรมที่นิยมในงาน Data", "category": "เทคโนโลยี"},
]

# 4. แปลงเป็น Vector และบันทึก (Upsert)
points = []
print("⏳ กำลังแปลงข้อมูลและบันทึก...")
for doc in docs:
    vector = model.encode(doc["text"]).tolist()
    
    # สร้าง Point (ต้องมี id, vector, และ payload)
    points.append(PointStruct(
        id=doc["id"], 
        vector=vector, 
        payload={"content": doc["text"], "category": doc["category"]}
    ))

client.upsert(
    collection_name=collection_name,
    points=points
)
print(f"✅ บันทึกข้อมูล {len(docs)} รายการ สำเร็จ!")

# ==========================================
# 5. ลองค้นหา (Search)
# ==========================================
query_text = "อยากปลูกต้นไม้ต้องทำไง"  # <-- ลองเปลี่ยนคำถามตรงนี้ได้
print(f"\n🔍 โจทย์ค้นหา: '{query_text}'")

# แปลงคำถามเป็น Vector
query_vector = model.encode(query_text).tolist()

# สั่ง Qdrant ค้นหา
search_result = client.query_points(
    collection_name=collection_name,
    query=query_vector,
    limit=2  # ขอ 2 อันดับแรก
).points

# แสดงผลลัพธ์
for hit in search_result:
    print("-" * 30)
    print(f"📄 พบ: {hit.payload['content']}")
    print(f"🏷️ หมวด: {hit.payload['category']}")
    print(f"📊 ความเหมือน (Score): {hit.score:.4f}")