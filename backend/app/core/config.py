from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_ROOT = BACKEND_ROOT.parent


class Settings:
    app_name = "Auto Reporter API"
    api_prefix = "/api"
    database_path = BACKEND_ROOT / "data" / "auto_reporter.db"
    storage_root = OUTPUT_ROOT / "storage"
    frontend_dist = OUTPUT_ROOT / "frontend" / "dist"
    raw_data_max_concurrency = 5
    allowed_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]


settings = Settings()
