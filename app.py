"""Flask app for testing chatbot message validation."""

import json
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from ChatBot import (
    chat_with_bot,
    parse_stringified_json,
    system_prompt,
    validate_chat_messages,
)

load_dotenv()

app = Flask(__name__)
frontend_url = os.getenv("FRONTEND_URL")
if not frontend_url:
    raise RuntimeError("FRONTEND_URL environment variable is required")

CORS(app, resources={r"/*": {"origins": frontend_url.rstrip("/")}})


@app.post("/validate-messages")
def validate_messages():
    """Validate messages supplied as stringified JSON."""
    body = request.get_json(silent=True)
    stringified_data = body.get("data") if isinstance(body, dict) else None

    if stringified_data is None:
        stringified_data = request.get_data(as_text=True)

    if not isinstance(stringified_data, str) or not stringified_data.strip():
        return jsonify({"error": "Provide stringified JSON in 'data'"}), 400

    try:
        parsed_data = parse_stringified_json(stringified_data)
        validated_data = validate_chat_messages(parsed_data)
    except (json.JSONDecodeError, TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"messages": validated_data})


@app.post("/chat")
def chat():
    """Return chat history with the system prompt and assistant response."""
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    messages = body.get("messages")
    if not isinstance(messages, list):
        return jsonify({"error": "Provide messages in 'messages'"}), 400

    try:
        validated_messages = validate_chat_messages(messages)
        chat_history = chat_with_bot(system_prompt, validated_messages)
    except (TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400

    frontend_messages = [
        message
        for message in chat_history
        if message.get("role") != "system"
    ]
    return jsonify({"messages": frontend_messages})


if __name__ == "__main__":
    app.run(debug=True)
