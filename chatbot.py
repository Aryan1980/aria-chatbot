import requests
import os
import json
import datetime
from dotenv import load_dotenv

load_dotenv(".env")

API_KEY = os.getenv("GROQ_API_KEY")
URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"
LOG_FILE = "chat_log.txt"

SYSTEM_PROMPT = """You are Aria, a sharp and practical AI assistant 
built for CS students. You explain technical concepts clearly, 
give code examples when helpful, and never waste words."""


def call_api(messages):
    response = requests.post(
        URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "messages": messages,
            "max_tokens": 1024,
            "temperature": 0.7
        }
    )

    if response.status_code != 200:
        print(f"Error {response.status_code}: {response.text}")
        return None, None

    data = response.json()
    reply = data["choices"][0]["message"]["content"]
    tokens = data["usage"]["total_tokens"]
    return reply, tokens


def save_to_log(role, content):
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {role.upper()}: {content}\n\n")


def print_history(messages):
    print("\n--- Conversation History ---")
    for msg in messages:
        if msg["role"] == "system":
            continue
        role = "You" if msg["role"] == "user" else "Aria"
        print(f"{role}: {msg['content'][:100]}...")  # first 100 chars
    print("----------------------------\n")


def main():
    print("=== Aria — AI Chatbot ===")
    print("Commands: 'quit' | 'clear' (reset history) | 'history' (show chat) | 'save' (save log)")
    print()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    total_tokens_used = 0

    while True:
        try:
            user_input = input("You: ").strip()
        except KeyboardInterrupt:
            print("\nBye!")
            break

        # commands
        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "q"]:
            print(f"\nTotal tokens used this session: {total_tokens_used}")
            print("Bye!")
            break

        if user_input.lower() == "clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("History cleared.\n")
            continue

        if user_input.lower() == "history":
            print_history(messages)
            continue

        if user_input.lower() == "save":
            print(f"Conversation saved to {LOG_FILE}\n")
            continue

        # normal message
        messages.append({"role": "user", "content": user_input})
        save_to_log("user", user_input)

        print("Aria: ", end="", flush=True)
        reply, tokens = call_api(messages)

        if reply:
            print(reply)
            print(f"\n[tokens used: {tokens}]\n")

            messages.append({"role": "assistant", "content": reply})
            save_to_log("aria", reply)
            total_tokens_used += tokens


if __name__ == "__main__":
    main()