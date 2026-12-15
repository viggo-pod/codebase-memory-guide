"""Unit tests for clean-repo."""

from src.app import handle_request, health_check


def test_health_check():
    res = health_check()
    assert res["status"] == "ok"


def test_handle_request():
    assert handle_request({"action": "ping"})["accepted"] is True
