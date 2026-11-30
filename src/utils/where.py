# name the cloud this container is running on, from a variable set each platform sets
import os


def running_on():
    if os.environ.get("K_SERVICE"):
        return "Google Cloud Run"
    if os.environ.get("CONTAINER_APP_NAME") or os.environ.get("IDENTITY_ENDPOINT"):
        return "Azure Container Apps"
    if os.environ.get("ECS_CONTAINER_METADATA_URI_V4"):
        return "AWS ECS"
    return "a local Docker container"
