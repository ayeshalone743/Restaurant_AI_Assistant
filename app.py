
import streamlit as st

from config import GROQ_API_KEY, GEMINI_API_KEY

st.write("Groq key detected:", bool(GROQ_API_KEY))
st.write("Gemini key detected:", bool(GEMINI_API_KEY))
from src.ai_engine import (
    generate_response,
    ask_groq,
    ask_gemini
)


st.set_page_config(
    page_title="Restaurant AI Assistant",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Restaurant AI Assistant")
st.caption("Your intelligent restaurant management assistant")


# Conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Model lists
@st.cache_resource
def get_groq_client_models():
    if not GROQ_API_KEY:
        return []

    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        return sorted([
            m.id for m in client.models.list().data
            if not any(x in m.id.lower()
                       for x in ["whisper", "guard", "embedding", "speech", "tts"])
        ])
    except Exception:
        return ["llama-3.3-70b-versatile"]


@st.cache_resource
def get_gemini_client_models():
    if not GEMINI_API_KEY:
        return ["gemini-2.5-flash"]]

    try:
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)
        available = []

        for model in client.models.list():
            name = model.name.replace("models/", "")
            if "embedding" not in name.lower():
                available.append(name)

        return sorted(set(available))
    except Exception:
        return []


groq_models = get_groq_client_models()
gemini_models = get_gemini_client_models()


# Sidebar
with st.sidebar:

    st.header("⚙️ Settings")

    provider = st.selectbox(
        "Select AI Provider",
        [
            providers = ["Groq", "Gemini"]
            "Groq",
            "Gemini",
            "Qwen"
        ]
    )

    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("Connection Status")

    st.write("🟢 Groq configured" if GROQ_API_KEY else "🔴 Groq key missing")
    st.write("🟢 Gemini configured" if GEMINI_API_KEY else "🔴 Gemini key missing")
    st.write("🟢 Qwen local model configured")

    st.caption("Qwen requires Ollama to be running.")


# Model selection
st.subheader("Choose your model")

selected_models = {}

if provider == "Groq":
    if groq_models:
        selected_models["Groq"] = st.selectbox("Groq model", groq_models)
    else:
        st.warning("No Groq models available.")

elif provider == "Gemini":
    if gemini_models:
        selected_models["Gemini"] = st.selectbox("Gemini model", gemini_models)
    else:
        st.warning("No Gemini models available.")

elif provider == "Qwen":
    st.info("Local Qwen model: hf.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_K_M")

else:
    st.info("Automatic fallback: Groq → Gemini → Qwen")

    if groq_models:
        selected_models["Groq"] = groq_models[0]

    if gemini_models:
        selected_models["Gemini"] = gemini_models[0]


# Display conversation
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# User input
st.divider()

prompt = st.text_area(
    "Write your message",
    placeholder="Ask me anything...",
    height=100,
    key="user_prompt"
)

if st.button("Send Message ➤", type="primary", use_container_width=True):

    if not prompt.strip():
        st.warning("Please enter a message.")

    else:
        history = st.session_state.messages.copy()

        request_messages = history + [
            {"role": "user", "content": prompt}
        ]

        with st.spinner("AI is thinking..."):

            answer, successful_provider, errors = generate_response(
                provider,
                selected_models,
                request_messages
            )

        if answer:

            st.session_state.messages.append({
                "role": "user",
                "content": prompt
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            st.toast(f"Response generated using {successful_provider}")
            st.rerun()

        else:
            st.error("All selected AI providers failed.")

            for error in errors:
                st.warning(error)
