from qdrant_client import QdrantClient

# เชื่อมต่อ Qdrant ที่เรารันไว้ (Port 6333)
client = QdrantClient("localhost", port=6333)

# ลองสร้าง Collection เล่นๆ (เหมือนสร้างตาราง)
try:
    client.create_collection(
        collection_name="test_collection",
        vectors_config={"size": 4, "distance": "Dot"}
    )
    print("✅ เชื่อมต่อ Qdrant สำเร็จและสร้าง Collection ได้แล้ว!")
except Exception as e:
    print(f"❌ เกิดข้อผิดพลาด: {e}")