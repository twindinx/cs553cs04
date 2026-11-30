import io
import os
from PIL import Image
from google import genai
from google.genai import types

from src.config.settings import critique_prompt
from src.models.critique import Critique, parse_response
from src.models.remote_model import MAX_IMAGE_SIDE

VERTEX_MODEL = os.environ.get("VERTEX_MODEL", "gemini-3.8-flash")


def jpeg_bytes(image_path: str) -> bytes:
    # downscale the image similar to the remote model
    with Image.open(image_path) as source:
        image = source.convert("RGB")
        image.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=88)
        return buffer.getvalue()


def vertex_critique(image_path, aspect, temperature, top_p) -> Critique:
    client = genai.Client(
        vertexai=True,
        project=os.environ.get("GOOGLE_CLOUD_PROJECT"),
        location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"),
    )
    response = client.models.generate_content(
        model=VERTEX_MODEL,
        contents=[
            types.Part.from_bytes(data=jpeg_bytes(image_path), mime_type="image/jpeg"),
            critique_prompt(aspect),
        ],
        config=types.GenerateContentConfig(
            temperature=temperature,
            top_p=top_p,
            max_output_tokens=1024,
            thinking_config=types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.LOW
            ),
        ),
    )

    score, evaluation = parse_response(response.text or "")
    return Critique(
        score=score, evaluation=evaluation, model_name=VERTEX_MODEL, route="Vertex AI"
    )
