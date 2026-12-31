import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from schemas import ExtractionResult
from prompts import EXPENSE_EXTRACTION_PROMPT


# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY is missing!")

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(
        timeout=60_000,  # milliseconds
        # Retries timeouts, dropped connections, 429 and 5xx with backoff.
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
)

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


def extract_expenses(message=None, image_path=None):

    if not message and not image_path:
        raise ValueError("Provide a message or receipt image.")

    contents = [
        EXPENSE_EXTRACTION_PROMPT,
        f"Today's date is {date.today().isoformat()}.",
    ]

    if message:
        contents.append(f"Technician message:\n{message}")

    # image_path can be one path or a list of paths
    if isinstance(image_path, (str, Path)):
        image_path = [image_path]

    for item in image_path or []:
        path = Path(item)

        if not path.is_file():
            raise FileNotFoundError(f"Image not found: {path}")

        mime_type = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp"
        }.get(path.suffix.lower())

        if mime_type is None:
            raise ValueError("Unsupported image format.")

        contents.append(
            types.Part.from_bytes(
                data=path.read_bytes(),
                mime_type=mime_type
            )
        )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExtractionResult,
            temperature=0
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return ExtractionResult.model_validate_json(response.text)