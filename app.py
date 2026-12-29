"""Flask app for testing chatbot message validation."""

import json

from flask import Flask, jsonify, request

from ChatBot import parse_stringified_json, validate_chat_messages

app = Flask(__name__)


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


if __name__ == "__main__":
    app.run(debug=True)
