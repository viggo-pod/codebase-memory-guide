"""Clean service entrypoint with explicit input validation."""

from .config import get_endpoint, get_port


def health_check() -> dict:
    return {"status": "ok", "port": get_port(), "endpoint": get_endpoint()}


def handle_request(payload: dict) -> dict:
    if not isinstance(payload, dict) or "action" not in payload:
        raise ValueError("Missing required 'action' field")
    return {"accepted": True, "action": str(payload["action"])}
