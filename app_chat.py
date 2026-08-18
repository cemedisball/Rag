import streamlit as st #Lib ที่เอาไว้ตกแต่งหน้าเว็บ
import time #ตัวหน่วงเวลา

from database import get_document_list #ฟังก์ชันค้นหาเอกสารที่เกี่ยวข้อง
from qdrant_manager import search_vectors_qdrant #คลาสจัดการฐานข้อมูล Qdrant
from ai_engine import get_embedding, query_ollama_stream #ฟังก์ชันติดต่อกับโมเดล AI
from pdf_handler import process_and_save_pdf #ฟังก์ชันจัดการไฟล์ PDF

st.set_page_config(page_title="Test RAG", page_icon=":books:")
st.title("Fine Research")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
    
with st.sidebar:
    st.header("Upload Document")
    uploaded_file = st.file_uploader("Choose a file", type=["pdf"])
    if uploaded_file is not None:
        if st.button("Process and Save"):
            with st.spinner("Processing..."):
                success , message = process_and_save_pdf(uploaded_file)
                if success:
                    st.success("File processed and saved successfully!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"Error: {message}")
    st.divider()

    st.subheader("File")
    files = get_document_list()
    if len(files) > 0:
        for file in files:
            clean_name = file.replace("documents : ","")
            st.text(f"- {clean_name}")
    else:
        st.info("No files uploaded yet.")

tab_search, tab_chat = st.tabs(["Search", "Chat"])

with tab_search:
    st.write("จะตอบเฉพาะข้อมูลที่มีในเอกสารที่มีในฐานข้อมูลเท่านั้น")
    with st.form("search_form"):
        col1, col2 = st.columns([4,1], vertical_alignment="bottom")
        with col1:
            search_text = st.text_input("พิมพ์คำถามลงที่นี่", "")
        with col2:
            search_button = st.form_submit_button("ค้าหา")
    if search_button and search_text.strip() != "":
        st.divider()
        vector = get_embedding(search_text)  
        results =search_vectors_qdrant(vector)
        if len(results) > 0:
            st.success(f"Found {len(results)} relevant documents.")
            context_data = ""
            
            for i, item in enumerate(results):
                content = item[0] 
                source = item[1]
                
                context_data += f" - {content}\n"
                with st.expander(f"แหล่งข้อมูลที่ {i+1} (จาก {source})"):
                    st.write(content)
            st.info("Generating answer from AI...")
            my_prompt = f"""
            ข้อมูลอ้างอิง:
            {context_data}
            คำถาม: {search_text}
            หน้าที่: ตอบคำถามโดยอ้างอิงจากข้อมูลอ้างอิงด้านบนอย่างเคร่งครัด
            """
            st.write_stream(query_ollama_stream(my_promt))
        else:
            st.warning("No relevant documents found.")
    with tab_chat:
        st.write("คุยเเกี่ยวกับเนื้อหาทั่วไป")
        for chat in st.session_state.chat_history:
            with st.chat_message(chat["role"]):
                st.write(chat["content"])
                
        user_input = st.chat_input("ช่องพิมพ์คำถาม")
        
        if user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.write(user_input)
            with st.chat_message("assistant"):
                results_area = st.empty()
                full_response = ""
                
                chat_prompt =f"User ถามว่า: {user_input}\nAI ตอบว่า:"
                for chunk in query_ollama_stream(chat_prompt):
                    full_response += chunk
                    results_area.write(full_response + "▌")
                results_area.write(full_response)
            st.session_state.chat_history.append({"role": "assistant", "content": full_response})    
                