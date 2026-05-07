from flask import Flask, jsonify, request
from pinecone import Pinecone
from pinecone_plugins.assistant.models.chat import Message
import os


app = Flask(__name__)

PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY")
ASSISTANT_NAME = os.environ.get("ASSISTANT_NAME")
APP_API_KEY = os.environ.get("APP_API_KEY")

if not PINECONE_API_KEY:
    raise ValueError("Missing PINECONE_API_KEY environment variable")

if not ASSISTANT_NAME:
    raise ValueError("Missing ASSISTANT_NAME environment variable")

if not APP_API_KEY:
    raise ValueError("Missing APP_API_KEY environment variable")

pc = Pinecone(api_key=PINECONE_API_KEY)

assistant = pc.assistant.Assistant(
    assistant_name=ASSISTANT_NAME
)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "running",
        "message": "Pinecone Assistant Flask API is live."
    })


@app.route("/ask", methods=["POST"])
def ask():
    provided_key = request.headers.get("X-API-Key")

    if provided_key != APP_API_KEY:
        return jsonify({
            "error": "Unauthorized"
        }), 401

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "error": "Invalid or missing JSON body"
        }), 400

    question = data.get("question")

    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "error": "Question must be a non-empty string"
        }), 400

    try:
        chat_context = [
            Message(role="user", content=question.strip())
        ]

        response = assistant.chat(
            messages=chat_context
        )

        answer = response.message.content

        return jsonify({
            "answer": answer
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
