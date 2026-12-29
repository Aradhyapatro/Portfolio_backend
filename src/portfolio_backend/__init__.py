import os
import sys

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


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


def check_groq() -> None:
    """Validate Groq credentials and exit non-zero when they cannot be used."""
    try:
        api_key = get_groq_api_key()
        Groq(api_key=api_key).models.list()
    except Exception as error:
        print(f"Groq API check failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error

    print("Groq API check passed")


def main() -> None:
    print("Hello from portfolio-backend!")
