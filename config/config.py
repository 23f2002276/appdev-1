import os
import secrets
from datetime import timedelta
from pathlib import Path


def configure_app(app, overrides=None):
    instance = Path(app.instance_path)
    instance.mkdir(parents=True, exist_ok=True)
    secret_file = instance / "secret.key"
    if not secret_file.exists():
        try:
            with open(
                secret_file, "x", opener=lambda path, flags: os.open(path, flags, 0o600)
            ) as file:
                file.write(secrets.token_hex(32))
        except FileExistsError:
            pass
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secret_file.read_text().strip(),
        DATABASE=str(instance / "emp.sqlite"),
        ADMIN_EMAIL=os.environ.get("ADMIN_EMAIL", "admin@emp.local"),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD", "Admin@12345"),
        TIMEZONE=os.environ.get("EMP_TIMEZONE", "Asia/Kolkata"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        MAX_CONTENT_LENGTH=1024 * 1024,
        TEMPLATES_AUTO_RELOAD=True,
        SEND_FILE_MAX_AGE_DEFAULT=0,
    )
    if overrides:
        app.config.update(overrides)
