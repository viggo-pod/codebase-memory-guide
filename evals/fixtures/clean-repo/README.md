# Clean Sample Service

## Architecture
- `src/config.py`: Loads `APP_PORT` and `SERVICE_ENDPOINT` from environment variables.
- `src/app.py`: Exposes `health_check()` and `handle_request(payload)`.
- `tests/test_app.py`: Covers `health_check` and `handle_request` happy/error paths.
