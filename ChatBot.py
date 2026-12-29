import json
from collections.abc import Mapping
from typing import Any


def parse_stringified_json(data: str) -> dict[str, Any] | list[Any]:
    """Convert a stringified JSON value into a Python JSON object."""
    if not isinstance(data, str):
        raise TypeError("Input must be a stringified JSON value")

    parsed_data = json.loads(data)
    if not isinstance(parsed_data, (dict, list)):
        raise TypeError("Stringified JSON must contain an object or an array")
    return parsed_data


def validate_chat_messages(
    data: dict[str, Any] | list[Any],
) -> dict[str, Any] | list[dict[str, Any]]:
    """Validate chat messages and remove messages with a system role.

    ``data`` must be a parsed JSON object or array of message objects.
    Messages with ``role`` set to ``"system"`` are omitted.
    """
    if not isinstance(data, (dict, list)):
        raise TypeError("Chat data must be a parsed JSON object or array")

    is_single_message = isinstance(data, dict)
    messages = [data] if is_single_message else data

    if not isinstance(messages, list):
        raise TypeError("Chat data must be a JSON object or an array of objects")

    validated_messages: list[dict[str, Any]] = []
    for message in messages:
        if not isinstance(message, Mapping):
            raise TypeError("Each chat message must be a JSON object")

        message_dict = dict(message)
        role = message_dict.get("role", message_dict.get("user"))
        if not isinstance(role, str):
            raise ValueError("Each chat message must contain a string role")

        normalized_role = role.strip().lower()
        if normalized_role == "system":
            continue
        if normalized_role not in {"assistant", "user"}:
            raise ValueError(
                f"Invalid chat role {role!r}; expected 'assistant', 'user', or 'system'"
            )

        if "role" in message_dict:
            message_dict["role"] = normalized_role
        elif "user" in message_dict:
            message_dict["user"] = normalized_role

        validated_messages.append(message_dict)

    if is_single_message:
        return validated_messages[0] if validated_messages else {}
    return validated_messages

