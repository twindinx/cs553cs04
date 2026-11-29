from pathlib import Path
import os

# declare AI model
REMOTE_MODEL = "Qwen/Qwen3.8-27B"

# Select model provider
REMOTE_PROVIDER = "auto"

# daily limits on remote model calls, our team's HF Token pays for them
REMOTE_LIMIT_PER_IP = int(
    os.getenv("REMOTE_LIMIT_PER_IP", "20")
)  # per visitor (IP address) per day
REMOTE_LIMIT_TOTAL = int(
    os.getenv("REMOTE_LIMIT_TOTAL", "200")
)  # for all visitors per day
# keep the count outside repo folder so a redeploy won't reset them
USAGE_DB_PATH = Path.home() / ".photo_critic" / "usage.db"

# define max tokens
REMOTE_MAX_TOKENS = 2048

# both models have to output same markdown shape
# so UI can us them identically
# heading advice for both models
EVALUATION_HEADING = "How to improve"

# Declare the aspects of the image to evaluate
ASPECTS = [
    "Overall Gestalt",
    "Composition & Design",
    "Visual Elements & Structure",
    "Technical Execution",
    "Originality & Creativity",
]


# Ask remote model for score and advice in one reply
def critique_prompt(aspect: str) -> str:
    focus = f" in terms of {aspect}" if aspect else ""
    return f"""Rate this image's aesthetic quality.
Reply in exactly this format, once, and nothing else:

## Score: N / 100

### {EVALUATION_HEADING}
- <one concrete change, at most 15 words>
- <one concrete change, at most 15 words>
- <one concrete change, at most 15 words>

Rules:
- N is a whole number from 0 to 100, judging the image's overall aesthetic quality.
- Do NOT describe what the image shows. The user can already see it.
- Do NOT justify the score or add any prose outside the three bullets.
- Each bullet must name an action the artist can take{focus}.
- Output the format once. Do not repeat it."""
