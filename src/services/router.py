# send each critique to the remote model, inside the daily limits
# every model call goes through tracked_critique so it's measured

import logging
import os
import gradio as gr
from huggingface_hub import get_token

from src.models.remote_model import remote_critique
from src.services.quota import try_use_remote
from src.monitoring.metrics import IMAGE_BYTES, REQUESTS
from src.services.tracking import tracked_critique, client_ip
from src.models.vertex_model import vertex_critique

logger = logging.getLogger(__name__)


def score_artwork(
    image_path,
    aspect,
    temperature,
    top_p,
    request: gr.Request,
):
    #  return (markdown, status) for the UI
    if not image_path:
        # add 1 to {model="none", outcome="no_image"} to indicate that a request was made without an image
        REQUESTS.labels(model="none", outcome="no_image").inc()
        raise gr.Error("Please upload a photo before requesting a critique.")

    # record the size of the uploaded image in bytes
    IMAGE_BYTES.observe(os.path.getsize(image_path))

    # add Gemini 3.8 critique from Vertex AI when INFERENCE_PROVIDER=vertex
    use_vertex = os.environ.get("INFERENCE_PROVIDER") == "vertex"

    # check if token available
    # use our team token
    token = get_token()
    if not token and not use_vertex:
        REQUESTS.labels(model="remote", outcome="no_token").inc()
        raise gr.Error(
            "This server has no HF_TOKEN set. It cannot reach the remote model."
        )

    # with no local model fall back on, the daily limit now refuses the request if exceeded
    if not try_use_remote(client_ip(request)):
        REQUESTS.labels(model="remote", outcome="daily_limit").inc()
        raise gr.Error(
            "Today's limit for the remote model is reached. "
            "Please try again tomorrow or contact the site owner to increase the limit."
        )

    try:
        if use_vertex:
            result = tracked_critique(
                "vertex", vertex_critique, image_path, aspect, temperature, top_p, token
            )
        else:
            result = tracked_critique(
                "remote", remote_critique, image_path, aspect, temperature, top_p, token
            )
    except Exception as error:
        logger.exception("Critique failed")
        raise gr.Error(f"The model could not score this photo: {error}") from error
    return result.to_markdown(), result.to_status()
