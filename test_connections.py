from groq import Groq
from google import genai

from config import GROQ_API_KEY, GEMINI_API_KEY


def test_groq():

    print("\nTesting Groq connection...")

    try:
        client = Groq(api_key=GROQ_API_KEY)

        models = client.models.list()

        print("SUCCESS: Groq API connection established!")

        print("\nAvailable Groq models (first 10):")

        for model in models.data[:10]:
            print("-", model.id)

    except Exception as error:
        print("Groq connection failed:", error)


def test_gemini():

    print("\nTesting Gemini connection...")

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        models = client.models.list()

        print("SUCCESS: Gemini API connection established!")

        print("\nAvailable Gemini models:")

        for model in models:
            print("-", model.name)

    except Exception as error:
        print("Gemini connection failed:", error)


if __name__ == "__main__":

    if GROQ_API_KEY:
        test_groq()
    else:
        print("Groq API key missing!")

    if GEMINI_API_KEY:
        test_gemini()
    else:
        print("Gemini API key missing!")