import os

from prometheus_client import Counter, Gauge, Histogram, Info, start_http_server


def start_metrics_server():
    start_http_server(int(os.getenv("METRICS_PORT", 8000)))


REQUESTS = Counter(
    "photo_critic_requests_total",
    "Critique requests by model and outcome",
    ["model", "outcome"],
)

LATENCY = Histogram(
    "photo_critic_request_duration_seconds",
    "Time to produce one critique",
    ["model"],
    buckets=(0.5, 1, 2, 5, 10, 20, 30, 60, 120, 300),
)

IN_PROGRESS = Gauge(
    "photo_critic_requests_in_progress", "Number of critique requests in progress"
)

# get the score that the model gives
SCORES = Histogram(
    "photo_critic_scores",
    "Scores given by the model",
    ["model"],
    buckets=(10, 20, 30, 40, 50, 60, 70, 80, 90, 100),
)

# upload size in bytes, for example 1e5 = 100 KB, upto 2e7 - 20 MB
IMAGE_BYTES = Histogram(
    "photo_critic_image_bytes",
    "Size of uploaded photos in bytes",
    buckets=(1e5, 5e5, 1e6, 2e6, 5e6, 1e7, 2e7),
)

BUILD = Info("photo_critic_build", "Models this app runs")

for outcome in ("success", "error", "no_token", "daily_limit"):
    REQUESTS.labels(model="remote", outcome=outcome)
LATENCY.labels(model="remote")
SCORES.labels(model="remote")
REQUESTS.labels(model="none", outcome="no_image")
