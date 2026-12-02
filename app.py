import streamlit as st
import chromadb
from pypdf import PdfReader
from google import genai
from google.genai import types
from config import ai_model

#1. page configugation 

st.set_page_config(
    page_title="DocuChat AI",
    page_icon="📄",
    layout="wide"
)

st.title("📄 DocuChat AI: Apni pdf sy baten karen")

#2. Sidebar: API key aur pdf upload

with st.sidebar:
    st.header("⚙️ Setup")
    api_key = st.text_input("Write Gemini API Key:", type="password")
    uploaded_file = st.file_uploader("Upload Your PDF file:",type=["pdf"])

    if st.button("New Chat/Reset"):
        st.session_state.clear()
        st.rerun()

#3 function for pdf procss.run when pdf upload

def process_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text =""

    for page in reader.pages:
        text +=page.extract_text()+ "\n"

    #text chunking

    chunks = []
    chunk_size, overlap = 700,150
    start = 0

    while start < len(text) :
        chunks.append(text[start:start + chunk_size])
        start +=(chunk_size - overlap)

    #ChromaDB me save

    chromadb_client = chromadb.Client()
    #delete old collection for new data

    try:
        chromadb_client.delete_collection("user_pdf")
    except:
        pass

    collection = chromadb_client.create_collection(name="user_pdf")
    ids=[f"id_{i}" for i in range(len(chunks))]
    collection.add(documents=chunks,ids=ids)
    return collection,len(chunks)

#4 ager pdf upload ho gye to us ko memory me process kren

if uploaded_file and "collection" not in st.session_state:
    with st.spinner("PDF parhi ja rhi hai aur database bn rha hai"):
        collection,total_chunks = process_pdf(uploaded_file)
        st.session_state.collection = collection
        st.session_state.messages= []
        st.sidebar.success(f"✅ PDF Ready! ({total_chunks} chunks bane)")

#5 chat interface

if "messages" in st.session_state:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if user_q :=st.chat_input("Ask any question about pdf..."):
        if not api_key:
            st.error("first write api key in left sidebar")
        else:
            #user ka swal dekhaen
            with st.chat_message("user"):
                st.markdown(user_q)
            st.session_state.messages.append(
                {
                    "role":"user",
                    "content":user_q
                }
            )

            #RAG search + Gemini Answer

            with st.chat_message("assistant"):
                with st.spinner("Searching answer in PDF"):
                    results = st.session_state.collection.query(
                        query_texts=[user_q],
                        n_results=3
                    )

                    context = "\n---\n".join(results["documents"][0])

                    prompt = f"""
                    Diye gye PDF contect ko parh kr sawal ka jawab den. Ager jawab is me nahi hai toh likh den k 'ye malomat is docuement me mojood nai hain'

                    Context:
                    {context}

                    Sawal:
                    {user_q}
                    """

                    client = genai.Client(api_key=api_key)
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents = prompt,
                        config=types.GenerateContentConfig(
                            temperature=0.1
                        )
                    )

                    st.markdown(response.text)
                st.session_state.messages.append(
                    {
                        "role":"assistant",
                        "content":response.text
                    }
                )
    else:
        st.info("👈 Shuru karne ke liye left sidebar se koi bhi PDF file upload karein.")    