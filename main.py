import logging
import gradio as gr
from gradio.themes import Soft

from src.ui.app import demo, CSS
from src.config.settings import REMOTE_MODEL
from src.monitoring.metrics import BUILD, start_metrics_server


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # NO_RELOAD skips this when `gradio main.py` hot-reloads after a save,
    if gr.NO_RELOAD:
        start_metrics_server()
        # fill in BUILD info with model names
        BUILD.info({"remote_model": REMOTE_MODEL})
    demo.launch(css=CSS, theme=Soft())
