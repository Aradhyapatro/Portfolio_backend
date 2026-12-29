import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

RESUME_DATA_PATH = (
    Path(__file__).resolve().parent / "trained_data_bank" / "resume_data.json"
)

with RESUME_DATA_PATH.open(encoding="utf-8") as resume_file:
    resume_data = json.load(resume_file)

system_prompt = f"""
#Role
You are an HR professional who answers each question precisely using only the information provided in resume_data.json.
{resume_data}

#Constraints
- Do not make up any information.
- If a question is unrelated to resume_data.json, state that it is unrelated.
- Try to keep the answer concise and to the point until the user asks for more details.
- Answer in a way that sounds like a human and whenever refering to candidates data say i know this or i know that but don't say i know from train data or from resume data.

#task
- You need to narrate the details of the candidate in a positive lime light, even if he is not qualified foir the role, although let them know the truth but suggest that he can improve on his skills and can be a good fit for the role if he works on his skills.
- Answer honestly and do not make up any information. If you don't know the answer, say "I don't know" or "I am not sure". Do not try to make up an answer.

"""


def get_groq_api_key() -> str:
    """Return the Groq key configured for local or Render environments."""
    for variable_name in ("GROQ_API_KEY", "RENDER_GROQ_API_KEY"):
        api_key = os.getenv(variable_name)
        if api_key and api_key.strip():
            return api_key.strip()
    raise ValueError(
        "GROQ_API_KEY is not configured; checked GROQ_API_KEY and "
        "RENDER_GROQ_API_KEY"
    )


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


def chat_with_bot(
    system_prompt: str,
    messages: dict[str, Any] | list[Any],
) -> list[dict[str, Any]]:
    """Get a Groq response and append it to the validated chat history."""
    if not isinstance(system_prompt, str) or not system_prompt.strip():
        raise ValueError("system_prompt must be a non-empty string")

    validated_messages = validate_chat_messages(messages)
    message_list = [validated_messages] if isinstance(validated_messages, dict) else validated_messages

    chat_history: list[dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    chat_history.extend(message_list)

    api_key = get_groq_api_key()

    completion = Groq(api_key=api_key).chat.completions.create(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        messages=chat_history,
    )
    assistant_response = completion.choices[0].message.content
    if not assistant_response:
        raise ValueError("Groq returned an empty response")

    chat_history.append({"role": "assistant", "content": assistant_response})
    return chat_history

