# import streamlit as st
# import random # เพิ่มตัวช่วยสุ่ม
# from database import get_document_list
# # from database import get_document_list, search_vectors
# from qdrant_manager import search_vectors_qdrant as search_vectors # <-- ใช้อันนี้แทน (ตั้งชื่อเหมือนเดิมจะได้ไม่ต้องแก้โค้ดข้างล่าง)
# from ai_engine import get_embedding, query_ollama_stream
# # from ai_engine import get_embedding, query_gemini_stream
# from pdf_handler import process_and_save_pdf

# st.set_page_config(page_title="Universal AI Search", page_icon="🧠", layout="wide")

# # ==========================================
# # Sidebar (เหมือนเดิม)
# # ==========================================
# with st.sidebar:
#     st.header("📂 จัดการไฟล์")
#     uploaded_file = st.file_uploader("เพิ่ม PDF ใหม่", type=['pdf'])
#     if uploaded_file and st.button("บันทึกเข้าระบบ"):
#         with st.spinner("กำลังอ่านไฟล์..."):
#             success, msg = process_and_save_pdf(uploaded_file)
#             if success:
#                 st.success(f"บันทึกสำเร็จ! ({msg} chunks)")
#                 st.rerun()
#             else:
#                 st.error(f"Error: {msg}")
    
#     st.divider()
#     # ดึงรายชื่อไฟล์จริงจาก DB
#     doc_list = get_document_list()
#     st.write(f"📚 **เอกสารในระบบ ({len(doc_list)}):**")
#     if doc_list:
#         for doc in doc_list:
#             clean_name = doc.replace("เอกสาร: ", "")
#             st.caption(f"📄 {clean_name}")
#     else:
#         st.info("ว่างเปล่า")

# # ==========================================
# # Main Screen (ส่วนที่เป็น Dynamic)
# # ==========================================

# st.title("🧠 AI Knowledge Base")
# st.caption("ถาม-ตอบ จากเอกสารที่คุณมี (รองรับทุกประเภทข้อมูล)")

# # Form ค้นหา
# with st.form("search_form"):
#     col1, col2 = st.columns([5, 1])
#     with col1:
#         query = st.text_input("ค้นหา:", placeholder="พิมพ์คำถามที่นี่...", label_visibility="collapsed")
#     with col2:
#         submitted = st.form_submit_button("ค้นหา 🚀", use_container_width=True)

# # --- [ไฮไลท์สำคัญ] สร้างปุ่มแนะนำจากไฟล์ที่มีอยู่จริง ---
# if not query:
#     if not doc_list:
#         # กรณีไม่มีไฟล์เลย
#         st.warning("⚠️ ยังไม่มีข้อมูลในระบบ กรุณาอัปโหลดไฟล์ PDF ที่แถบซ้ายมือก่อนครับ")
#     else:
#         st.markdown("### 💡 ตัวอย่างคำถาม (จากไฟล์ของคุณ):")
        
#         # สุ่มไฟล์มา 3 อัน (ถ้ามีน้อยกว่า 3 ก็เอาเท่าที่มี)
#         random_docs = random.sample(doc_list, min(3, len(doc_list)))
        
#         cols = st.columns(3)
#         for i, doc in enumerate(random_docs):
#             clean_name = doc.replace("เอกสาร: ", "")
#             # ตัดชื่อไฟล์ให้สั้นถ้ามันยาวเกินไป
#             short_name = (clean_name[:20] + '..') if len(clean_name) > 20 else clean_name
            
#             with cols[i]:
#                 st.info(f"📄 **{short_name}**")
#                 # สร้างปุ่มถามแบบอัตโนมัติ
#                 if st.button(f"สรุป {short_name}", key=f"btn_{i}"):
#                     query = f"ช่วยสรุปใจความสำคัญของเอกสาร '{clean_name}' ให้หน่อย"
#                     submitted = True

#     # แสดงรายการหัวข้อทั้งหมดแบบ Tag
#     if doc_list:
#         st.divider()
#         st.write("หัวข้อเอกสารทั้งหมด:")
#         tags = ""
#         for doc in doc_list:
#             clean = doc.replace("เอกสาร: ", "").replace(".pdf", "")
#             tags += f"`{clean}` "
#         st.markdown(tags)

# # ==========================================
# # Logic การค้นหา (เหมือนเดิม)
# # ==========================================
# if submitted and query:
#     st.write(f"**กำลังค้นหา:** {query}")
    
#     try:
#         # 1. Search
#         query_vector = get_embedding(query)
#         results = search_vectors(query_vector)

#         # 2. Context
#         context = ""
#         refs = []
#         if results:
#             for row in results:
#                 context += f"- ({row[1]}): {row[0]}\n"
#                 refs.append(row[1])
#         else:
#             context = "ไม่พบข้อมูล"

#         # 3. Prompt (Dynamic List)
#         all_docs_str = ", ".join([d.replace("เอกสาร: ", "") for d in doc_list])
        
#         final_prompt = f"""
#         คุณคือผู้ช่วยวิจัย ตอบคำถามโดยใช้ข้อมูลอ้างอิงด้านล่างนี้เท่านั้น
        
#         [รายการเอกสารที่มี]: {all_docs_str}
#         [เนื้อหาที่ค้นเจอ]: {context}
#         [คำถาม]: {query}
        
#         ตอบเป็นภาษาไทย:
#         """

#         # 4. Output
#         st.divider()
#         st.subheader("📝 คำตอบ:")
#         result_box = st.empty()
#         full_resp = ""
        
#         with st.spinner("🤖 AI กำลังประมวลผล..."):
#             for chunk in query_ollama_stream(final_prompt):
#                 full_resp += chunk
#                 result_box.markdown(full_resp + "▌")
        
#         result_box.markdown(full_resp)

#         # 5. Refs
#         if refs:
#             with st.expander("📚 แหล่งที่มา (References)"):
#                 for r in set(refs):
#                     st.caption(f"• {r.replace('เอกสาร: ', '')}")

#     except Exception as e:
#         st.error(f"Error: {e}")

import streamlit as st
import random # เพิ่มตัวช่วยสุ่ม
from database import get_document_list
# from database import get_document_list, search_vectors
from qdrant_manager import search_vectors_qdrant as search_vectors # <-- ใช้อันนี้แทน (ตั้งชื่อเหมือนเดิมจะได้ไม่ต้องแก้โค้ดข้างล่าง)
from ai_engine import get_embedding, query_ollama_stream
# from ai_engine import get_embedding, query_gemini_stream
from pdf_handler import process_and_save_pdf

st.set_page_config(page_title="Universal AI Search", page_icon="🧠", layout="wide")

# ==========================================
# Sidebar (เหมือนเดิม)
# ==========================================
with st.sidebar:
    st.header("📂 จัดการไฟล์")
    uploaded_file = st.file_uploader("เพิ่ม PDF ใหม่", type=['pdf'])
    if uploaded_file and st.button("บันทึกเข้าระบบ"):
        with st.spinner("กำลังอ่านไฟล์..."):
            success, msg = process_and_save_pdf(uploaded_file)
            if success:
                st.success(f"บันทึกสำเร็จ! ({msg} chunks)")
                st.rerun()
            else:
                st.error(f"Error: {msg}")
    
    st.divider()
    # ดึงรายชื่อไฟล์จริงจาก DB
    doc_list = get_document_list()
    st.write(f"📚 **เอกสารในระบบ ({len(doc_list)}):**")
    if doc_list:
        for doc in doc_list:
            clean_name = doc.replace("เอกสาร: ", "")
            st.caption(f"📄 {clean_name}")
    else:
        st.info("ว่างเปล่า")

# ==========================================
# Main Screen (ส่วนที่เป็น Dynamic)
# ==========================================

st.title("🧠 AI Knowledge Base")
st.caption("ถาม-ตอบ จากเอกสารที่คุณมี (รองรับทุกประเภทข้อมูล)")

# Form ค้นหา
with st.form("search_form"):
    col1, col2 = st.columns([5, 1])
    with col1:
        query = st.text_input("ค้นหา:", placeholder="พิมพ์คำถามที่นี่...", label_visibility="collapsed")
    with col2:
        submitted = st.form_submit_button("ค้นหา 🚀", use_container_width=True)

# --- [ไฮไลท์สำคัญ] สร้างปุ่มแนะนำจากไฟล์ที่มีอยู่จริง ---
if not query:
    if not doc_list:
        # กรณีไม่มีไฟล์เลย
        st.warning("⚠️ ยังไม่มีข้อมูลในระบบ กรุณาอัปโหลดไฟล์ PDF ที่แถบซ้ายมือก่อนครับ")
    else:
        st.markdown("### 💡 ตัวอย่างคำถาม (จากไฟล์ของคุณ):")
        
        # สุ่มไฟล์มา 3 อัน (ถ้ามีน้อยกว่า 3 ก็เอาเท่าที่มี)
        random_docs = random.sample(doc_list, min(3, len(doc_list)))
        
        cols = st.columns(3)
        for i, doc in enumerate(random_docs):
            clean_name = doc.replace("เอกสาร: ", "")
            # ตัดชื่อไฟล์ให้สั้นถ้ามันยาวเกินไป
            short_name = (clean_name[:20] + '..') if len(clean_name) > 20 else clean_name
            
            with cols[i]:
                st.info(f"📄 **{short_name}**")
                # สร้างปุ่มถามแบบอัตโนมัติ
                if st.button(f"สรุป {short_name}", key=f"btn_{i}"):
                    query = f"ช่วยสรุปใจความสำคัญของเอกสาร '{clean_name}' ให้หน่อย"
                    submitted = True

    # แสดงรายการหัวข้อทั้งหมดแบบ Tag
    if doc_list:
        st.divider()
        st.write("หัวข้อเอกสารทั้งหมด:")
        tags = ""
        for doc in doc_list:
            clean = doc.replace("เอกสาร: ", "").replace(".pdf", "")
            tags += f"`{clean}` "
        st.markdown(tags)

# ==========================================
# Logic การค้นหา (เหมือนเดิม)
# ==========================================
if submitted and query:
    st.write(f"**กำลังค้นหา:** {query}")
    
    try:
        query_vector = get_embedding(query)
        results = search_vectors(query_vector)
        
        if results:
            found_files = list( set([row[1].replace("เอกสาร","")for row in results]))
            tab1, tab2 ,tab3 = st.tabs(["📂 รายชื่อไฟล์ที่พบ", "🤖 ให้ AI สรุปคำตอบ", "🔍 ดูเนื้อหาดิบ"])
            with tab1:
                st.success(f"ระบบพบข้อมูลที่เกี่ยวข้องในเอกสาร {len(found_files)} ฉบับ:")
                cols = st.columns(3)
                for i, file_name in enumerate(found_files):
                    cols[i % 3].info(f"• {file_name}")
            with tab2:
                st.info("นี่คือคำตอบที่สรุปโดย AI จากข้อมูลที่ค้นพบ:")
                context = ""
                for row in results:
                    context += f"- ({row[1]}): {row[0]}\n"
                    
                all_docs_str = ", ".join([d.replace("เอกสาร: ", "") for d in doc_list])
                final_prompt = f"""
                คำสั่ง: คุณคือ AI ผู้ช่วยสรุปข้อมูล
            
            กฎเหล็กในการตอบ:
            1. ให้ตอบคำถามโดยใช้ข้อมูลจาก [เนื้อหาที่ค้นเจอ] เท่านั้น
            2. ถ้าข้อมูลมีคำตอบ **"ห้าม"** ขึ้นต้นประโยคด้วยคำว่า "ขออภัย", "ขอโทษ" หรือ "เสียใจ" ให้ตอบเนื้อหาทันที
            3. ถ้าใน [เนื้อหาที่ค้นเจอ] ไม่มีคำตอบจริงๆ ให้ตอบสั้นๆ แค่ว่า "ไม่พบข้อมูลในเอกสารชุดนี้"
            
            [เนื้อหาที่ค้นเจอ]: {context}
            [คำถาม]: {query}
            
            คำตอบ (ภาษาไทย):
                """
                
                results_box = st.empty()
                full_resp = ""
                
                with st.spinner("🤖 AI กำลังประมวลผล..."):
                    for chunk in query_ollama_stream(final_prompt):
                        full_resp += chunk
                        results_box.markdown(full_resp + "▌")
                results_box.markdown(full_resp)
            with tab3:
                st.caption("เนื้อหาท่อนที่ AI หยิบมาใช้ (สำหรับตรวจสอบความถูกต้อง)")
                for row in results:
                    with st.expander(f"มาจาก {row[1]}"):
                        st.write(row[0])
        else:
            st.warning("ไม่พบข้อมูลที่เกี่ยวข้องในระบบ")
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาด: {e}")
                