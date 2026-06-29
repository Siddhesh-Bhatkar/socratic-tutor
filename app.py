import uuid
import requests
from flask import Flask, render_template, request, jsonify
from database import init_db, save_conversation, get_history

app = Flask(__name__)

with open("socratic_prompt.txt", "r") as f:
    SYSTEM_PROMPT = f.read().strip()

OLLAMA_API_URL = "http://localhost:11434/api/generate"

init_db()


def build_prompt(conversation_history: list, new_question: str) -> str:
    # Mistral-7B-Instruct expects:
    # <s>[INST] user turn [/INST] assistant turn</s><s>[INST] ... [/INST]
    prompt = ""

    for i, msg in enumerate(conversation_history):
        if msg["role"] == "user":
            content = msg["content"]
            if i == 0:
                content = f"{SYSTEM_PROMPT}\n\n{content}"
            prompt += f"<s>[INST] {content} [/INST]"
        elif msg["role"] == "assistant":
            prompt += f" {msg['content']}</s>"

    # Append the new question
    if not conversation_history:
        prompt += f"<s>[INST] {SYSTEM_PROMPT}\n\n{new_question} [/INST]"
    else:
        prompt += f"<s>[INST] {new_question} [/INST]"

    return prompt


@app.route("/")
def index():
    session_id = str(uuid.uuid4())
    return render_template("index.html", session_id=session_id)


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    question = data.get("question", "").strip()
    session_id = data.get("session_id", str(uuid.uuid4()))
    conversation_history = data.get("conversation_history", [])

    if not question:
        return jsonify({"error": "Question is required"}), 400

    try:
        prompt = build_prompt(conversation_history, question)

        payload = {
            "model": "neural-chat:7b",
            "prompt": prompt,
            "stream": False,
        }

        print(f"Sending to Ollama: model={payload['model']}", flush=True)
        resp = requests.post(OLLAMA_API_URL, json=payload, timeout=120)
        resp.raise_for_status()
        result = resp.json()
        ai_response = result.get("response", "").strip()

        if not ai_response:
            return jsonify({"error": "No response from model"}), 500

        conversation_history.append({"role": "user", "content": question})
        conversation_history.append({"role": "assistant", "content": ai_response})

        save_conversation(session_id, question, ai_response)

        return jsonify({
            "response": ai_response,
            "conversation_history": conversation_history,
        })

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Request timed out — Ollama may be slow. Please try again."
        }), 504
    except requests.exceptions.RequestException as exc:
        return jsonify({"error": f"Ollama API error: {exc}"}), 500
    except Exception as exc:
        return jsonify({"error": f"Server error: {exc}"}), 500


@app.route("/api/history/<session_id>")
def history(session_id):
    rows = get_history(session_id)
    return jsonify(rows)


if __name__ == "__main__":
    app.run(debug=True, threaded=True)
