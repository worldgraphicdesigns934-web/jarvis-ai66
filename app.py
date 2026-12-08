
import json
import io
import os
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from streamlit_mic_recorder import mic_recorder
from google import genai

st.set_page_config(
    page_title="JARVIS AI",
    page_icon="🤖",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #050b18, #0b1830, #050b18);
    color: #e5f4ff;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    padding-top: 2rem;
    max-width: 1100px;
}
h1, h2, h3, p, label {
    color: #d9f2ff !important;
}
.hero {
    text-align: center;
    padding: 25px;
    border: 1px solid #087fa8;
    border-radius: 20px;
    background: linear-gradient(135deg, #08182d, #102a46);
    box-shadow: 0 0 25px #007da855;
    margin-bottom: 25px;
}
.hero h1 {
    color: #36d9ff !important;
    font-size: 48px;
    letter-spacing: 8px;
    text-shadow: 0 0 20px #00bfff;
}
.hero p {
    color: #8bdfff !important;
    letter-spacing: 3px;
}
.orb {
    margin: 20px auto;
    width: 145px;
    height: 145px;
    border-radius: 50%;
    background: radial-gradient(circle, #42dfff, #0873b5 45%, #06172e 72%);
    box-shadow: 0 0 25px #00cfff, 0 0 65px #0077ff88;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 65px;
}
div.stButton > button {
    background: linear-gradient(90deg, #007da8, #00bce0);
    color: white;
    border: 1px solid #4de4ff;
    border-radius: 12px;
    padding: 10px 22px;
    font-weight: bold;
    width: 100%;
}
div.stButton > button:hover {
    background: #00a9d1;
    color: white;
    box-shadow: 0 0 18px #00cfff;
}
div[data-testid="stChatMessage"] {
    background: #0c2038;
    border: 1px solid #145274;
    border-radius: 14px;
    padding: 12px;
}
section[data-testid="stSidebar"] {
    background: #071426;
    border-right: 1px solid #087fa8;
}
input {
    background-color: #10243b !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("""
<div class="hero">
    <h1>J.A.R.V.I.S</h1>
    <div class="orb">🤖</div>
    <p>PERSONAL ARTIFICIAL INTELLIGENCE</p>
    <p>● SYSTEM ONLINE</p>
</div>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("## ⚙️ SYSTEM SETTINGS")
    api_key = st.text_input(
        "Gemini API Key",
        type="password"
    )
    language = st.selectbox(
        "Assistant Language",
        ["Urdu", "English"]
    )
    st.divider()
    st.markdown("### 🤖 JARVIS")
    st.caption("Your personal AI assistant")
    st.caption("Voice + Chat + AI")

speech_language = "ur-PK" if language == "Urdu" else "en-US"
tts_language = "ur" if language == "Urdu" else "en"

HISTORY_FILE = "chat_history.json"

# ---------- HISTORY ----------
def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []

def save_history(messages):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

if "messages" not in st.session_state:
    st.session_state.messages = load_history()

# ---------- VOICE INPUT ----------
st.markdown("## 🎙️ Voice Command")
st.caption("Record dabao, apna sawal bolo aur Stop dabao.")

audio_result = mic_recorder(
    start_prompt="🎙️ START RECORDING",
    stop_prompt="⏹️ STOP RECORDING",
    key="jarvis_mic",
    format="wav"
)

if audio_result and audio_result.get("bytes"):
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio_result["bytes"])) as source:
            audio = recognizer.record(source)

        recognized_text = recognizer.recognize_google(
            audio,
            language=speech_language
        )
        st.session_state.question_input = recognized_text
        st.success("JARVIS ne suna: " + recognized_text)

    except sr.UnknownValueError:
        st.warning("Awaaz samajh nahi aayi. Dobara try karo.")
    except Exception as e:
        st.error(f"Voice error: {e}")

# ---------- CHAT INPUT ----------
st.markdown("## 💬 CHAT WITH JARVIS")

question = st.text_input(
    "Apna sawal likho:",
    key="question_input",
    placeholder="Hello JARVIS..."
)

if st.button("🚀 SEND TO JARVIS", type="primary"):
    if not question.strip():
        st.warning("Pehle apna sawal likho ya voice record karo.")
    elif not api_key:
        st.error("Sidebar mein Gemini API Key enter karo.")
    else:
        try:
            client = genai.Client(api_key=api_key)

            history = "\n".join(
                f'{m["role"]}: {m["content"]}'
                for m in st.session_state.messages[-10:]
            )

            prompt = (
                "Tum mera personal assistant JARVIS ho. "
                "Asaan Roman Urdu mein jawab do. "
                "User English mein baat kare to English mein jawab de sakte ho.\n"
                + history
                + f"\nuser: {question.strip()}\nassistant:"
            )

            with st.spinner("🤖 JARVIS is thinking..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            answer = response.text or "Maaf karo, jawab nahi mila."

            st.session_state.messages.extend([
                {"role": "user", "content": question.strip()},
                {"role": "assistant", "content": answer}
            ])

            save_history(st.session_state.messages)
            st.rerun()

        except Exception as e:
            st.error(f"Gemini error: {e}")

# ---------- CHAT HISTORY ----------
st.divider()
st.markdown("## 📡 CONVERSATION HISTORY")

last_answer = ""

if st.session_state.messages:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    last_answer = next(
        (
            m["content"]
            for m in reversed(st.session_state.messages)
            if m["role"] == "assistant"
        ),
        ""
    )

    if st.button("🔊 PLAY LAST ANSWER"):
        try:
            audio_out = io.BytesIO()
            gTTS(
                text=last_answer,
                lang=tts_language
            ).write_to_fp(audio_out)

            st.audio(
                audio_out.getvalue(),
                format="audio/mp3",
                autoplay=True
            )
        except Exception as e:
            st.error(f"Voice output error: {e}")

    if st.button("🗑️ CLEAR CHAT HISTORY"):
        st.session_state.messages = []
        save_history([])
        st.rerun()

else:
    st.info("JARVIS ready hai. Apna pehla sawal poochho.")

st.markdown("""
<div style="text-align:center; color:#4ebbd8; padding:25px;">
    JARVIS AI SYSTEM | POWERED BY GEMINI
</div>
""", unsafe_allow_html=True)
