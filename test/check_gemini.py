import google.generativeai as genai
import os
from dotenv import load_dotenv
import sys

# โหลด API Key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

print("="*30)
print(f"🐍 Python Version: {sys.version.split()[0]}")
# เช็คเวอร์ชัน Library (ต้องเป็น 0.7.0 ขึ้นไปถึงจะดี)
try:
    print(f"📦 Google GenAI Version: {genai.__version__}")
except:
    print("📦 Google GenAI Version: หาไม่เจอ (อาจจะเก่ามาก)")
print("="*30)

if not api_key:
    print("❌ ไม่พบ API Key ในไฟล์ .env")
else:
    print("✅ พบ API Key แล้ว กำลังเชื่อมต่อ...")
    genai.configure(api_key=api_key)

    try:
        print("\n📋 รายชื่อโมเดลที่ใช้ได้:")
        found_any = False
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"   - {m.name}")
                found_any = True
        
        if not found_any:
            print("⚠️ เชื่อมต่อได้ แต่ไม่พบโมเดล (ลองเช็ค API Key หรือ Project ในเว็บ Google)")
        else:
            print("\n✅ สำเร็จ! ให้เลือกชื่อจากรายการข้างบนไปใส่ในโค้ด")
            
    except Exception as e:
        print(f"\n❌ เกิดข้อผิดพลาด: {e}")