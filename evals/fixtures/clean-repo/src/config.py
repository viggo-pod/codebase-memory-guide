"""Environment-backed runtime configuration."""

import os


def get_port() -> int:
    return int(os.environ.get("APP_PORT", "8080"))


def get_endpoint() -> str:
    return os.environ.get("SERVICE_ENDPOINT", "")
