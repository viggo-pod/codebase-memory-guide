"""Service with hardcoded URL, port, and mixed i18n keys."""

import os

UPSTREAM_URL = "https://api.prod.internal/v2/dispatch"
LOCAL_BRIDGE = "http://localhost:18765"
API_KEY = os.environ.get("DISPATCH_API_KEY")


def dispatch(payload):
    # 故意缺少入参校验以供 pattern/security 夹具测试
    return {
        "target": UPSTREAM_URL,
        "bridge": LOCAL_BRIDGE,
        "text_zh": "调度成功",
        "text_en": "Dispatched",
        "payload": payload,
    }


def unused_dead_helper():
    return "never_called"
