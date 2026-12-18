import ollama

response = ollama.chat(
    model="hf.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_K_M",
    messages=[
        {
            "role": "user",
            "content": "Hello! Introduce yourself as a restaurant AI assistant."
        }
    ]
)

print("\nQWEN RESPONSE:")
print(response["message"]["content"])