
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_API_KEY = os.getenv("ADZUNA_API_KEY")

ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY", "in")


def validate_config():
    missing = []

    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")

    if not ADZUNA_APP_ID:
        missing.append("ADZUNA_APP_ID")

    if not ADZUNA_API_KEY:
        missing.append("ADZUNA_API_KEY")

    if missing:
        raise ValueError(
            "Missing environment variables: "
            + ", ".join(missing)
        )
