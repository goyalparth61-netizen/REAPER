import requests
import json

BASE = "http://127.0.0.1:8000"

endpoints = [
    ("GET", "/"),
    ("GET", "/api/health"),
    ("GET", "/api/status"),
    ("GET", "/api/agents/status"),
    ("GET", "/api/runs"),
    ("GET", "/api/repairs"),
    ("GET", "/api/repositories"),
    ("GET", "/api/v1/dashboard/stats"),
    ("GET", "/api/v1/system/health"),
    ("GET", "/api/v1/system/status"),
    ("GET", "/api/v1/system/agents"),
]

print("=== PROBING REAPER API ENDPOINTS ===")
for method, ep in endpoints:
    try:
        r = requests.request(method, f"{BASE}{ep}", timeout=5)
        print(f"{method:4} {ep:25} -> HTTP {r.status_code}")
    except Exception as e:
        print(f"{method:4} {ep:25} -> FAILED: {e}")
