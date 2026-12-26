import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
DEBUG = os.getenv("DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "roadsafety.urls"
INSTALLED_APPS = []
MIDDLEWARE = []
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "DIRS": [BASE_DIR / "roadsafety" / "templates"]}]

DEMO = os.getenv("DB_ENGINE") != "mssql"
if DEMO:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "demo.sqlite3"}}
else:
    DATABASES = {"default": {
        "ENGINE": "mssql", "HOST": os.getenv("DB_HOST", "localhost"),
        "NAME": os.getenv("DB_NAME", "DW_RoadSafety"),
        "USER": os.getenv("DB_USER", ""), "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "OPTIONS": {"driver": "ODBC Driver 17 for SQL Server",
                    "extra_params": "" if os.getenv("DB_USER") else "Trusted_Connection=yes"}}}

# Lien d'intégration Power BI, collé dans roadsafety/powerbi_url.txt
_f = BASE_DIR / "roadsafety" / "powerbi_url.txt"
POWERBI_URL = _f.read_text(encoding="utf-8-sig").strip() if _f.exists() else ""
