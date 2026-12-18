 import streamlit as st
import google.generativeai as genai
import edge_tts
import asyncio
import tempfile
import os
from PIL import Image
import PyPDF2

st.set_page_config(page_title="MITRA AI • మిత్ర ULTRA", page_icon="🕉️", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #0B132B; color: #FFFFFF; }
section[data-testid="stSidebar"] { background-color: #1C2541; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background-color: #1C2541; padding: 8px; border-radius: 10px; flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { color: #E0E1DD; font-weight: 600; border-radius: 6px; padding: 6px 12px; }
.stTabs [aria-selected="true"] { background-color: #3A506B !important; color: #FFD166 !important; }
div.stButton > button { background-color: #3A506B; color: #FFFFFF; border: 1px solid #5BC0BE; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

LANGUAGES = {
    "English": "en-IN-NeerjaNeural",
    "Telugu (తెలుగు)": "te-IN-ShrutiNeural",
    "Kannada (ಕನ್ನಡ)": "kn-IN-SapnaNeural",
    "Hindi (हिन्दी)": "hi-IN-SwaraNeural",
    "Tamil (தமிழ்)": "ta-IN-PallaviNeural",
    "Malayalam (മലയാളം)": "ml-IN-SobhanaNeural",
    "Marathi (मराठी)": "mr-IN-AarohiNeural",
    "Bengali (বাংলা)": "bn-IN-TanishaaNeural",
    "Gujarati (ગુજરાતી)": "gu-IN-DhwaniNeural",
    "Punjabi (ਪੰਜਾਬੀ)": "pa-IN-OjasNeural",
    "Odia (ଓଡ଼ିଆ)": "or-IN-SubhasiniNeural",
    "Assamese (অসমীয়া)": "as-IN-YashicaNeural",
    "Urdu (اردو)": "ur-IN-GulNeural",
    "Sanskrit (संस्कृतम्)": "hi-IN-SwaraNeural",
    "Konkani (कोंकणी)": "mr-IN-AarohiNeural",
    "Maithili (मैथिली)": "hi-IN-SwaraNeural",
    "Dogri (डोगरी)": "hi-IN-SwaraNeural",
    "Kashmiri (कॉशुर)": "ur-IN-GulNeural",
    "Manipuri (মৈতৈলোন্)": "bn-IN-TanishaaNeural",
    "Bodo (बड़ो)": "hi-IN-SwaraNeural",
    "Santhali (ᱥᱟᱱᱛᱟᱲᱤ)": "hi-IN-SwaraNeural",
    "Sindhi (سنڌي)": "ur-IN-GulNeural",
    "Nepali (नेपाली)": "ne-NP-HemkalaNeural",
}

with st.sidebar:
    st.markdown("## 🕉️ MITRA AI ULTRA")
    default_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
    api_key = st.text_input("Gemini API Key", value=default_key, type="password")
    lang = st.selectbox("22 Indian Languages", list(LANGUAGES.keys()))
    emotion_mode = st.selectbox("Assistant Tone", ["Warm & Empathetic", "Motivational Coach", "Simple & Easy (Low Literacy Friendly)", "Professional Expert"])
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if api_key:
    genai.configure(api_key=api_key)

def ask_gemini(prompt, image=None):
    if not api_key:
        return "⚠️ Please enter your Gemini API Key in the left sidebar (or add it to Streamlit Secrets)."
    model = genai.GenerativeModel("gemini-2.5-flash")
    sys_instruction = f"You are MITRA AI, an empathetic Indian super-assistant. Respond in {lang} with a {emotion_mode} tone."
    full_prompt = f"{sys_instruction}\n\n{prompt}"
    if image is not None:
        return model.generate_content().text
    return model.generate_content(full_prompt).text

st.markdown("# ☸️ MITRA AI • మిత్ర ULTRA")
st.caption("22 Languages • Krishi • Health • Tutor • News • Business • ఓం నమో వేంకటేశాయ")

tabs = st.tabs([
    "💬 Emotion Chat",
    "🌾 Krishi Farming",
    "🎙️ 22-Lang Voice",
    "📄 Docs & Reports",
    "📚 Math & Science",
    "🏃 Health & Fitness",
    "📰 Regional News",
    "💼 Business & Markets",
    "💻 Code Studio"
])

with tabs[0]:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    if prompt := st.chat_input("Talk to Mitra in any of 22 Indian languages..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            reply = ask_gemini(f"Detect the user's emotion and respond supportively: {prompt}")
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})

with tabs[1]:
    st.subheader("🌾 Krishi Mitra • Crop, Soil & Mandi Advisor")
    topic = st.selectbox("Farming Category", ["Leaf/Crop Disease Diagnosis", "Soil & Organic Remedies", "Irrigation & Sowing Calendar", "Mandi Strategy & Yield"])
    crop = st.text_input("Crop & District/State (e.g., Ragi, Bengaluru Rural / Paddy, Guntur):")
    photo = st.file_uploader("Upload Crop/Leaf Photo", type=["png", "jpg", "jpeg"], key="farm_img")
    q = st.text_area("Describe crop issue or question:")
    if st.button("🌱 Get Farming Solution"):
        img = Image.open(photo) if photo else None
        if img:
            st.image(img, width=280)
        st.markdown(ask_gemini(f"Expert Indian agronomist advice for {topic}. Crop/Place: {crop}. Question: {q}. Include organic & safe chemical options.", img))

with tabs[2]:
    st.subheader("🎙️ Native Indian Voice Synthesizer")
    v_text = st.text_area("Text to speak:", "Om Namo Venkateshaya! Namaste, how can I help you today?")
    if st.button("🔊 Speak Now"):
        out_mp3 = os.path.join(tempfile.gettempdir(), "mitra_voice.mp3")
        async def synth():
            await edge_tts.Communicate(v_text, voice=LANGUAGES[lang]).save(out_mp3)
        asyncio.run(synth())
        st.audio(out_mp3, autoplay=True)

with tabs[3]:
    st.subheader("📄 Medical Reports, Images & PDF Reader")
    up = st.file_uploader("Upload Medical Report, Document, or Image", type=["png", "jpg", "jpeg", "pdf"], key="doc_up")
    dq = st.text_input("Instruction:", "Explain key findings in simple, easy-to-understand language and remind to consult a doctor.")
    if up and st.button("🔍 Analyze Document"):
        if up.type == "application/pdf":
            reader = PyPDF2.PdfReader(up)
            txt = "\n".join(p.extract_text() or "" for p in reader.pages)
            st.markdown(ask_gemini(f"{dq}\n\nDocument text:\n{txt[:15000]}"))
        else:
            img = Image.open(up)
            st.image(img, width=280)
            st.markdown(ask_gemini(dq, img))

with tabs[4]:
    st.subheader("📚 Step-by-Step Math & Science Tutor")
    subj = st.selectbox("Subject", ["Mathematics", "Physics", "Chemistry", "Biology", "Computer Science"])
    prob = st.text_area("Enter equation or science question:")
    if st.button("✨ Solve Step-by-Step"):
        st.markdown(ask_gemini(f"Solve this {subj} problem step-by-step with clear formulas and final answer: {prob}"))

with tabs[5]:
    st.subheader("🏃 Daily Fitness, Steps & Calorie Estimator")
    col1, col2, col3 = st.columns(3)
    weight = col1.number_input("Weight (kg)", 30.0, 200.0, 65.0)
    height = col2.number_input("Height (cm)", 100.0, 230.0, 170.0)
    steps = col3.number_input("Today's Steps", 0, 50000, 6000)
    if st.button("📊 Calculate Health Metrics"):
        bmi = weight / ((height / 100) ** 2)
        cal_burned = round(steps * 0.04 * (weight / 65.0), 1)
        st.metric("BMI", f"{bmi:.1f}")
        st.metric("Estimated Calories Burned", f"{cal_burned} kcal")
        st.markdown(ask_gemini(f"Give a short, encouraging daily wellness & hydration tip for someone with BMI {bmi:.1f} and {steps} steps today."))

with tabs[6]:
    st.subheader("📰 Easy-to-Read Regional & Student News Digest")
    region = st.text_input("City / State (e.g., Bengaluru, Karnataka / Hyderabad, Telangana):", "Bengaluru, Karnataka")
    audience = st.selectbox("Reading Level", ["Students & Exam Prep", "Parents & Families", "Simple Audio-Friendly Summary"])
    if st.button("🗞️ Generate Topic Briefing"):
        st.markdown(ask_gemini(f"Provide an educational overview of key ongoing civic, science, agriculture, and technology themes relevant to {region}, tailored for {audience}."))

with tabs[7]:
    st.subheader("💼 Small Business Tactics & Financial Education")
    biz_q = st.text_area("Ask about business growth, marketing, or financial concepts:")
    if st.button("📈 Get Strategy & Concepts"):
        st.markdown(ask_gemini(f"Provide practical small-business tactics and educational financial concepts (no personal investment advice) for: {biz_q}"))

with tabs[8]:
    st.subheader("💻 Multi-Language Code Studio")
    code_lang = st.selectbox("Programming Language", ["Python", "JavaScript", "HTML/CSS", "C++", "Java", "SQL"])
    code_task = st.text_area("Describe the program or bug to fix:")
    if st.button("⚡ Generate Clean Code"):
        st.markdown(ask_gemini(f"Write clean, well-structured {code_lang} code with brief explanation for: {code_task}"))
