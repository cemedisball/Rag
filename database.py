import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    """เชื่อมต่อฐานข้อมูล"""
    return psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )

def get_document_list():
    """ดึงรายชื่อเอกสารทั้งหมด"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT category FROM items ORDER BY category")
        docs = [row[0] for row in cur.fetchall()]
        cur.close()
        conn.close()
        return docs
    except Exception:
        return []

def search_vectors(query_vector):
    """ค้นหาข้อมูล Vector ที่ใกล้เคียง"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT content, category, (embedding <=> %s::vector) as distance
        FROM items
        ORDER BY distance ASC
        LIMIT 5
    """, (query_vector,))
    results = cur.fetchall()
    cur.close()
    conn.close()
    return results