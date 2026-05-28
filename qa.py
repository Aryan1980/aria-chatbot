import requests
import os
from dotenv import load_dotenv

load_dotenv(".env")

API_KEY = os.getenv("GROQ_API_KEY")
URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"

def chat(messages):
    response = requests.post(
        URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "messages": messages,
            "max_tokens": 500,
            "temperature": 0.7
        }
    )

    if response.status_code != 200:
        print(f"Error {response.status_code}: {response.text}")
        return None

    data = response.json()
    return data["choices"][0]["message"]["content"]


def main():
    print(f"Key loaded: {str(API_KEY)[:8]}...")  # debug line

    print("=== AI Q&A (Groq + Llama 3) ===")
    print("Type 'quit' to exit\n")

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant for a CS student. Be concise and practical."
        }
    ]

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["quit", "exit", "q"]:
            print("Bye!")
            break

        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        reply = chat(messages)

        if reply:
            print(f"\nAI: {reply}\n")
            messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()