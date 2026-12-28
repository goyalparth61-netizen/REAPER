import json
import re
import httpx
from typing import Dict, Any, Optional

from app.core.config import settings
from app.core.logging import logger

def redact_sensitive(text: str) -> str:
    # Never transmit the application's configured secrets in an AI prompt.
    for secret in (settings.GEMINI_API_KEY, settings.JWT_SECRET_KEY,
                   settings.SMTP_PASSWORD, settings.SUPABASE_SECRET_KEY,
                   settings.GITHUB_PRIVATE_KEY, settings.GITHUB_WEBHOOK_SECRET):
        if secret and len(secret) >= 8:
            text = text.replace(secret, "[REDACTED]")
    # Best-effort filters for common credential formats in uploaded text.
    text = re.sub(r"-----BEGIN [^\n]*PRIVATE KEY-----.*?-----END [^\n]*PRIVATE KEY-----", "[REDACTED PRIVATE KEY]", text, flags=re.S)
    text = re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]{16,}", r"\1[REDACTED]", text)
    text = re.sub(r"(?i)((?:api[_-]?key|password|secret|access[_-]?token)\s*[:=]\s*[\"']?)[^\s\"',;]+", r"\1[REDACTED]", text)
    return text


class GeminiService:
    """
    Client for Google Gemini REST API.
    Provides structured AI reasoning and code generation for REAPER agents.
    """
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.primary_model = settings.AI_MODEL or "gemini-3.5-flash"
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    def is_available(self) -> bool:
        return bool(self.api_key and len(self.api_key.strip()) > 5)

    def generate_content(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        json_output: bool = False,
        timeout: float = 30.0
    ) -> Optional[str]:
        if not self.is_available():
            logger.warning("Assisted reasoning is not configured; using local analysis.")
            return None

        # Build payload
        contents = [{"parts": [{"text": redact_sensitive(prompt)}]}]
        payload: Dict[str, Any] = {"contents": contents}

        if system_instruction:
            payload["systemInstruction"] = {
                "parts": [{"text": redact_sensitive(system_instruction)}]
            }

        generation_config: Dict[str, Any] = {
            "temperature": 0.2,
            "maxOutputTokens": 4096
        }
        if json_output:
            generation_config["responseMimeType"] = "application/json"

        payload["generationConfig"] = generation_config

        url = f"{self.base_url}/{self.primary_model}:generateContent"

        try:
            with httpx.Client(timeout=timeout, follow_redirects=False, headers={"x-goog-api-key": self.api_key}) as client:
                res = client.post(url, json=payload)
                if res.status_code == 200:
                    data = res.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return redact_sensitive(parts[0].get("text", "").strip())
                elif res.status_code == 404:
                    # Model fallback
                    logger.warning("Assisted reasoning will retry with its configured fallback.")
                    fallback_url = f"{self.base_url}/gemini-3.8-flash:generateContent"
                    fallback_res = client.post(fallback_url, json=payload)
                    if fallback_res.status_code == 200:
                        data = fallback_res.json()
                        candidates = data.get("candidates", [])
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts", [])
                            if parts:
                                return redact_sensitive(parts[0].get("text", "").strip())
                    logger.error("Assisted reasoning fallback failed (HTTP %s)", fallback_res.status_code)
                else:
                    logger.error("Assisted reasoning request failed (HTTP %s)", res.status_code)
        except Exception as e:
            logger.error("Assisted reasoning request failed (%s)", type(e).__name__)

        return None

    def generate_json(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        timeout: float = 30.0
    ) -> Optional[Dict[str, Any]]:
        text = self.generate_content(
            prompt=prompt,
            system_instruction=system_instruction,
            json_output=True,
            timeout=timeout
        )
        if not text:
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Strip potential markdown formatting if returned
            clean = text.strip()
            if clean.startswith("```json"):
                clean = clean[7:]
            if clean.startswith("```"):
                clean = clean[3:]
            if clean.endswith("```"):
                clean = clean[:-3]
            try:
                return json.loads(clean.strip())
            except Exception:
                logger.warning("Assisted reasoning returned an unreadable result.")
                return None


gemini_service = GeminiService()
