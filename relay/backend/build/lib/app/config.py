import os
from pathlib import Path

_env_path = Path(__file__).resolve().parent.parent / ".env"
if _env_path.is_file():
    for _line in _env_path.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if not _line or _line.startswith("#") or "=" not in _line:
            continue
        _k, _v = _line.split("=", 1)
        os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

# Loaded from the environment in production; defaults keep local dev simple.
# In production (RELAY_ENV=production) the app refuses to start without a real JWT_SECRET.
RELAY_ENV = os.getenv("RELAY_ENV", "development")
JWT_SECRET = os.getenv("JWT_SECRET", "")
if not JWT_SECRET:
    if RELAY_ENV == "production":
        raise RuntimeError("JWT_SECRET must be set when RELAY_ENV=production")
    JWT_SECRET = "dev-only-secret-do-not-use-in-production"

# Comma separated list of web origins allowed to call the API.
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
JWT_TTL_DAYS = 30
DB_PATH = os.getenv("RELAY_DB_PATH", "relay.db")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")

LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini").strip()
LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "30"))
