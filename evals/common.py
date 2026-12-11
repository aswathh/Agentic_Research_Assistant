import json
from pathlib import Path

import httpx

GOLDEN = json.loads((Path(__file__).parent / "golden.json").read_text())

def ask(question: str) -> dict:
    r = httpx.post("http://localhost:8000/ask", json={"question": question}, timeout=120)
    r.raise_for_status()
    return r.json()