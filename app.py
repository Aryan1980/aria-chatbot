from flask import Flask, request, jsonify, render_template_string
import requests
import os
from dotenv import load_dotenv

load_dotenv(".env")

app = Flask(__name__)

API_KEY = os.getenv("GROQ_API_KEY")
URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are Aria, a sharp and practical AI assistant 
built for CS students. You explain technical concepts clearly, 
give code examples when helpful, and never waste words."""

# store conversations in memory (resets on server restart)
conversations = {}

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Aria Chatbot</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: sans-serif; background: #0f0f0f; color: #eee; height: 100vh; display: flex; flex-direction: column; }
        #header { padding: 16px 24px; border-bottom: 1px solid #222; font-weight: 600; font-size: 18px; }
        #chat { flex: 1; overflow-y: auto; padding: 24px; display: flex; flex-direction: column; gap: 16px; }
        .msg { max-width: 70%; padding: 12px 16px; border-radius: 12px; line-height: 1.6; font-size: 14px; white-space: pre-wrap; }
        .user { background: #1a1a2e; align-self: flex-end; border: 1px solid #333; }
        .aria { background: #0d2137; align-self: flex-start; border: 1px solid #1a3a5c; }
        .label { font-size: 11px; color: #666; margin-bottom: 4px; }
        #input-area { padding: 16px 24px; border-top: 1px solid #222; display: flex; gap: 12px; }
        #input { flex: 1; background: #1a1a1a; border: 1px solid #333; border-radius: 8px; padding: 12px 16px; color: #eee; font-size: 14px; outline: none; }
        #input:focus { border-color: #555; }
        #send { background: #1a3a5c; border: none; color: #eee; padding: 12px 20px; border-radius: 8px; cursor: pointer; font-size: 14px; }
        #send:hover { background: #1e4d7a; }
        #status { font-size: 12px; color: #555; padding: 4px 24px; }
    </style>
</head>
<body>
    <div id="header">Aria — AI Assistant</div>
    <div id="chat"></div>
    <div id="status"></div>
    <div id="input-area">
        <input id="input" placeholder="Ask anything..." autofocus />
        <button id="send" onclick="sendMessage()">Send</button>
    </div>

<script>
const sessionId = Math.random().toString(36).slice(2);
const chat = document.getElementById('chat');
const input = document.getElementById('input');
const status = document.getElementById('status');

function addMessage(role, text) {
    const wrapper = document.createElement('div');
    const label = document.createElement('div');
    const msg = document.createElement('div');
    label.className = 'label';
    label.textContent = role === 'user' ? 'You' : 'Aria';
    msg.className = 'msg ' + role;
    msg.textContent = text;
    wrapper.appendChild(label);
    wrapper.appendChild(msg);
    chat.appendChild(wrapper);
    chat.scrollTop = chat.scrollHeight;
}

async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;

    input.value = '';
    addMessage('user', text);
    status.textContent = 'Aria is thinking...';

    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text, session_id: sessionId })
        });

        const data = await res.json();

        if (data.reply) {
            addMessage('aria', data.reply);
            status.textContent = `Tokens used: ${data.tokens}`;
        } else {
            status.textContent = 'Error: ' + (data.error || 'something went wrong');
        }
    } catch(e) {
        status.textContent = 'Network error';
    }
}

input.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) sendMessage();
});
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    session_id = data.get("session_id", "default")
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "empty message"}), 400

    # get or create conversation for this session
    if session_id not in conversations:
        conversations[session_id] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    conversations[session_id].append({
        "role": "user",
        "content": user_message
    })

    response = requests.post(
        URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL,
            "messages": conversations[session_id],
            "max_tokens": 1024,
            "temperature": 0.7
        }
    )

    if response.status_code != 200:
        return jsonify({"error": response.text}), 500

    result = response.json()
    reply = result["choices"][0]["message"]["content"]
    tokens = result["usage"]["total_tokens"]

    conversations[session_id].append({
        "role": "assistant",
        "content": reply
    })

    return jsonify({"reply": reply, "tokens": tokens})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)