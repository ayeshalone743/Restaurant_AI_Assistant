
import streamlit as st

from config import GROQ_API_KEY, GEMINI_API_KEY
from src.ai_engine import generate_response


# ----------------------------------
# PAGE SETTINGS
# ----------------------------------

st.set_page_config(
    page_title="Restaurant AI Assistant",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ Restaurant AI Assistant")
st.caption("Your intelligent restaurant management assistant")


# ----------------------------------
# AI MODEL SETTINGS
# ----------------------------------

GROQ_MODEL = "openai/gpt-oss-120b"
GEMINI_MODEL = "gemini-3.8-flash"


# ----------------------------------
# SESSION STATE
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ----------------------------------
# SIDEBAR
# ----------------------------------

with st.sidebar:

    st.header("⚙️ Settings")

    provider = st.selectbox(
        "Select AI Provider",
        [
            "Auto (Groq → Gemini)",
            "Groq",
            "Gemini"
        ]
    )

    st.divider()

    st.subheader("Connection Status")

    st.write(
        "🟢 Groq configured"
        if GROQ_API_KEY
        else "🔴 Groq key missing"
    )

    st.write(
        "🟢 Gemini configured"
        if GEMINI_API_KEY
        else "🔴 Gemini key missing"
    )

    st.divider()

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by Groq and Google Gemini")


# ----------------------------------
# MODEL SELECTION
# ----------------------------------

st.subheader("Choose your model")

selected_models = {
    "Groq": GROQ_MODEL,
    "Gemini": GEMINI_MODEL
}

if provider == "Groq":
    st.info(f"Selected Groq model: {GROQ_MODEL}")

elif provider == "Gemini":
    st.info(f"Selected Gemini model: {GEMINI_MODEL}")

else:
    st.info("Automatic fallback: Groq → Gemini")


# ----------------------------------
# DISPLAY CONVERSATION
# ----------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ----------------------------------
# USER INPUT
# ----------------------------------

st.divider()

prompt = st.text_area(
    "Write your message",
    placeholder="Ask me anything about restaurant orders, menu, inventory or bills...",
    height=100,
    key="user_prompt"
)


# ----------------------------------
# SEND MESSAGE
# ----------------------------------

if st.button(
    "Send Message ➤",
    type="primary",
    use_container_width=True
):

    if not prompt.strip():

        st.warning("Please enter a message.")

    else:

        history = st.session_state.messages.copy()

        request_messages = history + [
            {
                "role": "user",
                "content": prompt
            }
        ]

        with st.spinner("AI is thinking..."):

            try:

                answer, successful_provider, errors = generate_response(
                    provider,
                    selected_models,
                    request_messages
                )

            except Exception as error:

                answer = None
                successful_provider = None
                errors = [str(error)]

        if answer:

            st.session_state.messages.append({
                "role": "user",
                "content": prompt
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            st.toast(
                f"Response generated using {successful_provider}"
            )

            st.rerun()

        else:

            st.error("AI providers could not generate a response.")

            for error in errors:
                st.warning(error)
