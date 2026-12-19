
from groq import Groq
from google import genai

from config import GROQ_API_KEY, GEMINI_API_KEY


# ----------------------------------
# OPTIONAL LOCAL OLLAMA
# ----------------------------------

try:
    import ollama
except ImportError:
    ollama = None


QWEN_MODEL = "hf.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_K_M"


# ----------------------------------
# SYSTEM PROMPT
# ----------------------------------

SYSTEM_PROMPT = """
You are a helpful and professional Restaurant AI Assistant.

You help users with:
- Restaurant orders
- Menu prices
- Inventory management
- Bill generation
- Sales reports

Never invent restaurant prices, inventory quantities,
or order records.

If restaurant data is unavailable,
ask the user for the required information.
"""


# ----------------------------------
# GROQ AI
# ----------------------------------

def ask_groq(model, messages):

    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    client = Groq(api_key=GROQ_API_KEY)

    conversation = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + messages

    response = client.chat.completions.create(
        model=model,
        messages=conversation,
        max_completion_tokens=1000
    )

    return response.choices[0].message.content


# ----------------------------------
# GEMINI AI
# ----------------------------------

import time


def ask_gemini(model, messages):

    if not GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=GEMINI_API_KEY)

    conversation = []

    for message in messages:
        role = (
            "model"
            if message["role"] == "assistant"
            else "user"
        )

        conversation.append({
            "role": role,
            "parts": [{"text": message["content"]}]
        })

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model,
                contents=conversation,
                config={
                    "system_instruction": SYSTEM_PROMPT,
                    "max_output_tokens": 1000
                }
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except Exception as error:
            error_message = str(error)

            if "503" in error_message and attempt < 2:
                time.sleep(2 ** (attempt + 1))
                continue

            raise


    return response.text


# ----------------------------------
# LOCAL QWEN AI
# ----------------------------------

def ask_qwen(messages):

    if ollama is None:
        raise RuntimeError("Ollama Python package is not installed.")

    conversation = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + messages

    response = ollama.chat(
        model=QWEN_MODEL,
        messages=conversation
    )

    return response["message"]["content"]


# ----------------------------------
# MAIN AI RESPONSE FUNCTION
# ----------------------------------

def generate_response(provider, models, messages):

    errors = []

    if provider == "Auto (Groq → Gemini)":
        providers = ["Groq", "Gemini"]

    else:
        providers = [provider]

    for current_provider in providers:

        try:

            if current_provider == "Groq":

                answer = ask_groq(
                    models.get("Groq", "openai/gpt-oss-120b"),
                    messages
                )

            elif current_provider == "Gemini":

                answer = ask_gemini(
                    models.get("Gemini", "gemini-3.8-flash"),
                    messages
                )

            elif current_provider == "Qwen":

                answer = ask_qwen(messages)

            else:
                raise ValueError("Unknown AI provider.")

            if answer and answer.strip():

                return answer, current_provider, errors

            errors.append(
                f"{current_provider}: Empty response."
            )

        except Exception as error:

            errors.append(
                f"{current_provider}: {str(error)}"
            )

    return None, None, errors
