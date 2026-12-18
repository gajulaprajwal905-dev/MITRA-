import streamlit as st
import google.generativeai as genai
import edge_tts
import asyncio
import tempfile
import os
from PIL import Image
import PyPDF2

st.set_page_config(page_title="MITRA AI • మిత్ర PRO", page_icon="🕉️", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #0B132B; color: #FFFFFF; }
section[data-testid="stSidebar"] { background-color: #1C2541; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; background-color: #1C2541; padding: 8px; border-radius: 10px; }
.stTabs [data-baseweb="tab"] { color: #E0E1DD; font-weight: 600; border-radius: 6px; padding: 8px 14px; }
.stTabs [aria-selected="true"] { background-color: #3A506B !important; color: #FFD166 !important; }
div.stButton > button { background-color: #3A506B; color: #FFFFFF; border: 1px solid #5BC0BE; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🕉️ MITRA AI PRO")
    default_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
    api_key = st.text_input("Gemini API Key", value=default_key, type="password")
    lang = st.selectbox("Language / భాష / भाषा", ["English", "Telugu (తెలుగు)", "Hindi (हिन्दी)"])
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if api_key:
    genai.configure(api_key=api_key)

st.markdown("# ☸️ MITRA AI • మిత్ర PRO")
st.caption("God Rooted and Sanatani • ఓం నమో వేంకటేశాయ")

tab_chat, tab_farm, tab_voice, tab_doc, tab_tutor = st.tabs([
    "💬 Chat AI",
    "🌾 Farming & Krishi AI",
    "🎙️ Voice AI",
    "📄 Document & Image AI",
    "📚 AI Tutor"
])

with tab_chat:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input("Ask Mitra anything in Telugu, Hindi, or English..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            if not api_key:
                reply = "Please enter your Gemini API Key in the left sidebar first."
            else:
                model = genai.GenerativeModel("gemini-2.5-flash")
                res = model.generate_content(f"Reply helpfully in {lang}. User: {prompt}")
                reply = res.text
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})

with tab_farm:
    st.subheader("🌾 Krishi Mitra • Smart Farming Solutions")
    farm_topic = st.selectbox("Select Farming Support", [
        "Crop Disease & Pest Diagnosis (Upload Leaf/Crop Photo)",
        "Soil Health, Fertilizer & Organic (Natural) Remedies",
        "Crop Selection, Sowing Calendar & Irrigation Plan",
        "Mandi Price Tips & Yield Improvement"
    ])
    crop_name = st.text_input("Crop Name & Region (e.g., Paddy / Cotton / Chilli / Tomato, Karnataka or AP):")
    crop_photo = st.file_uploader("Optional: Upload Photo of Affected Crop or Leaf", type=["png", "jpg", "jpeg"])
    farm_q = st.text_area("Describe your farming question or crop symptoms:")
    if st.button("🌱 Get Farming Solution"):
        if not api_key:
            st.warning("Please enter your Gemini API Key in the left sidebar.")
        else:
            model = genai.GenerativeModel("gemini-2.5-flash")
            farm_prompt = (
                f"You are an expert Indian agricultural scientist (Krishi Mitra). "
                f"Respond clearly in {lang} using simple, practical steps for farmers. "
                f"Category: {farm_topic}. Crop/Region: {crop_name}. Question: {farm_q}. "
                f"Include both organic/natural remedies and safe chemical dosage options if needed."
            )
            if crop_photo:
                img = Image.open(crop_photo)
                st.image(img, width=300)
                res = model.generate_content([farm_prompt, img])
            else:
                res = model.generate_content(farm_prompt)
            st.markdown(res.text)

with tab_voice:
    st.subheader("🎙️ Speak & Listen with Mitra")
    voice_text = st.text_area("Type text for Mitra to speak out loud:", "Om Namo Venkateshaya! Namaste, how can I help you today?")
    if st.button("🔊 Speak Out Loud"):
        voice_map = {"English": "en-IN-NeerjaNeural", "Telugu (తెలుగు)": "te-IN-ShrutiNeural", "Hindi (हिन्दी)": "hi-IN-SwaraNeural"}
        out_mp3 = os.path.join(tempfile.gettempdir(), "mitra_tab_tts.mp3")
        async def make_tts():
            await edge_tts.Communicate(voice_text, voice=voice_map[lang]).save(out_mp3)
        asyncio.run(make_tts())
        st.audio(out_mp3, autoplay=True)

with tab_doc:
    st.subheader("📄 Analyze Images, Medical Reports & PDFs")
    uploaded = st.file_uploader("Upload an Image or PDF", type=["png", "jpg", "jpeg", "pdf"])
    doc_q = st.text_input("What would you like Mitra to explain?", "Summarize this clearly in simple words.")
    if uploaded and st.button("🔍 Analyze File"):
        if not api_key:
            st.warning("Please enter your Gemini API Key in the left sidebar.")
        else:
            model = genai.GenerativeModel("gemini-2.5-flash")
            if uploaded.type == "application/pdf":
                reader = PyPDF2.PdfReader(uploaded)
                text_data = "\n".join(page.extract_text() or "" for page in reader.pages)
                res = model.generate_content(f"Respond in {lang}. {doc_q}\n\nDocument:\n{text_data[:15000]}")
            else:
                img = Image.open(uploaded)
                st.image(img, width=300)
                res = model.generate_content([f"Respond in {lang}. {doc_q}", img])
            st.markdown(res.text)

with tab_tutor:
    st.subheader("📚 Step-by-Step Math & Science Tutor")
    subject = st.selectbox("Subject", ["Mathematics", "Physics", "Chemistry", "Biology", "Coding"])
    problem = st.text_area("Enter your question or problem:")
    if st.button("✨ Solve Step-by-Step"):
        if not api_key:
            st.warning("Please enter your Gemini API Key in the left sidebar.")
        else:
            model = genai.GenerativeModel("gemini-2.5-flash")
            res = model.generate_content(f"Act as a patient {subject} tutor. Solve step-by-step in {lang}: {problem}")
            st.markdown(res.text)
