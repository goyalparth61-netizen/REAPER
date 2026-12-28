"""Interactive localhost configuration. Run with the backend virtualenv Python."""
from __future__ import annotations

import getpass
import os
from pathlib import Path
import secrets
import smtplib
import ssl
from email.message import EmailMessage

import httpx
from dotenv import dotenv_values, set_key

ENV = Path(__file__).resolve().parent / ".env"
MODEL_URL = "https://generativelanguage.googleapis.com/v1beta/models"


def save(values: dict[str, str]) -> None:
    ENV.touch(exist_ok=True, mode=0o600)
    if os.name != "nt":
        ENV.chmod(0o600)
    for key, value in values.items():
        set_key(str(ENV), key, value, quote_mode="always")


def configure_email(existing: dict) -> bool:
    print("\nEmail verification: use a dedicated Gmail sender with 2-Step Verification.")
    print("Create an app password at https://myaccount.google.com/apppasswords")
    sender = input("SMTP sender email (blank to keep current settings): ").strip()
    if not sender:
        return bool(existing.get("SMTP_HOST") and existing.get("SMTP_USERNAME") and existing.get("SMTP_PASSWORD"))
    password = getpass.getpass("Gmail app password (hidden, not your normal password): ").replace(" ", "")
    if not password:
        print("Skipped email setup; existing settings unchanged.")
        return False
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as client:
            client.ehlo()
            client.starttls(context=ssl.create_default_context())
            client.ehlo()
            client.login(sender, password)
            if input("Send a REAPER setup test email to the sender address? [Y/n] ").strip().lower() != "n":
                msg = EmailMessage()
                msg["From"] = sender
                msg["To"] = sender
                msg["Subject"] = "REAPER SMTP setup check"
                msg.set_content("REAPER successfully connected to its configured email service.")
                if client.send_message(msg):
                    raise RuntimeError("SMTP server declined the recipient.")
                print("Test message accepted by SMTP; check your inbox and spam folder.")
    except Exception as exc:
        print(f"SMTP check failed ({type(exc).__name__}). Credentials were not saved.")
        return False
    save({"SMTP_HOST": "smtp.gmail.com", "SMTP_PORT": "587", "SMTP_USERNAME": sender,
          "SMTP_PASSWORD": password, "SMTP_FROM_EMAIL": sender, "SMTP_TLS": "true"})
    print("SMTP authentication passed and local configuration saved.")
    return True


def configure_ai(existing: dict) -> bool:
    print("\nAssisted repair: obtain a key from https://aistudio.google.com/apikey")
    key = getpass.getpass("AI API key (hidden, blank to keep current settings): ").strip()
    if not key:
        key = existing.get("GEMINI_API_KEY") or existing.get("AI_API_KEY") or ""
    if not key:
        print("No key provided; assisted repair remains unconfigured.")
        return False
    try:
        with httpx.Client(timeout=20, follow_redirects=False, headers={"x-goog-api-key": key}) as client:
            models = []
            params = {"pageSize": 100}
            for _ in range(10):
                response = client.get(MODEL_URL, params=params)
                if response.status_code != 200:
                    print(f"AI credential/model discovery failed (HTTP {response.status_code}).")
                    return False
                data = response.json()
                for model in data.get("models", []):
                    name = model.get("name", "")
                    if name.startswith("models/") and "generateContent" in model.get("supportedGenerationMethods", []) and "flash" in name.lower() and not any(x in name.lower() for x in ("image", "audio", "tts", "live")):
                        models.append(name.removeprefix("models/"))
                if not data.get("nextPageToken"):
                    break
                params["pageToken"] = data["nextPageToken"]
            models = sorted(set(models))
            if not models:
                print("No compatible Flash text models found. No changes made.")
                return False
            print("Available compatible models:")
            for number, model in enumerate(models, 1):
                print(f"  {number}. {model}")
            preferred = existing.get("AI_MODEL")
            default = models.index(preferred) + 1 if preferred in models else next((i for i, m in enumerate(models, 1) if not any(x in m.lower() for x in ("preview", "experimental", "exp-"))), 1)
            selection = input(f"Choose a model [{default}]: ").strip() or str(default)
            if not selection.isdigit() or not 1 <= int(selection) <= len(models):
                print("Invalid model selection; existing settings preserved.")
                return False
            model = models[int(selection) - 1]
            if input("Run a small test inference (uses provider quota)? [y/N] ").strip().lower() == "y":
                response = client.post(f"{MODEL_URL}/{model}:generateContent", json={
                    "contents": [{"parts": [{"text": "Reply with OK."}]}],
                    "generationConfig": {"maxOutputTokens": 32},
                })
                if response.status_code != 200 or not response.json().get("candidates"):
                    print(f"Inference not verified (HTTP {response.status_code}). Existing settings preserved.")
                    return False
                print("AI test inference passed.")
            else:
                print("Model discovery passed; live inference was not tested.")
    except Exception as exc:
        print(f"AI configuration check failed ({type(exc).__name__}). No changes made.")
        return False
    save({"GEMINI_API_KEY": key, "AI_MODEL": model})
    print("AI configuration saved locally.")
    return True


def main() -> None:
    existing = dotenv_values(ENV) if ENV.exists() else {}
    if str(existing.get("APP_ENV", "")).lower() in {"prod", "production"}:
        raise SystemExit("This helper is for local development only. Use your production secret manager instead.")
    if existing.get("DATABASE_URL") and not existing["DATABASE_URL"].startswith("sqlite:"):
        raise SystemExit("Existing non-local database configuration detected. No settings changed.")
    defaults = {"APP_ENV": "development", "DEBUG": "false", "DATABASE_URL": "sqlite:///./reaper.db",
                "FRONTEND_URL": "http://localhost:5173", "ENABLE_DOCKER_SANDBOX": "false",
                "ENABLE_GITHUB_INTEGRATION": "false"}
    save({key: value for key, value in defaults.items() if not existing.get(key)})
    if not existing.get("JWT_SECRET_KEY") or len(existing["JWT_SECRET_KEY"]) < 32 or existing["JWT_SECRET_KEY"].startswith("your-"):
        save({"JWT_SECRET_KEY": secrets.token_urlsafe(48)})
    print("REAPER local integration setup. Credentials are saved only in backend/.env.")
    email_ok = configure_email(existing)
    ai_ok = configure_ai(existing)
    print("\nConfiguration summary:")
    print("SMTP:", "configured" if email_ok else "not verified or skipped")
    print("AI:", "configured" if ai_ok else "not verified or skipped")
    print("SQLite is retained. Docker is a separate prerequisite for verified repairs; GitHub integration is optional.")
    print("Restart the backend before requesting a fresh email code.")


if __name__ == "__main__":
    main()
