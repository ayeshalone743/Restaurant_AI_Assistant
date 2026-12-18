
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = (
    st.secrets.get("GROQ_API_KEY", None)
    if "GROQ_API_KEY" in st.secrets
    else os.getenv("GROQ_API_KEY")
)

GEMINI_API_KEY = (
    st.secrets.get("GEMINI_API_KEY", None)
    if "GEMINI_API_KEY" in st.secrets
    else os.getenv("GEMINI_API_KEY")
)


def check_api_keys():
    print("\nChecking API key configuration...\n")
    print("Groq API key:", "FOUND" if GROQ_API_KEY else "MISSING")
    print("Gemini API key:", "FOUND" if GEMINI_API_KEY else "MISSING")


if __name__ == "__main__":
    check_api_keys()
