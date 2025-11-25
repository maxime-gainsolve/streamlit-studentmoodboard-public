import json, os
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

_DEF_MODEL = os.getenv("OPENAI_TINY_MODEL", "gpt-4o-mini")

class AIError(RuntimeError):
    pass

def _client() -> "OpenAI":
    if OpenAI is None:
        raise AIError("OpenAI SDK not installed. Run: pip install openai>=1.40.0")
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise AIError("OPENAI_API_KEY missing in .env")
    return OpenAI()

def extract_keywords(text: str, max_k: int = 8) -> List[str]:
    """Return a list of concise, lowercase keywords (<= max_k)."""
    if not text or not text.strip():
        return []
    client = _client()
    sys = (
        "You extract up to N short keywords from the user's diary text. "
        "Return a pure JSON array of strings, lowercase, no duplicates, no commentary."
    )
    user = json.dumps({"text": text, "max": max_k})
    msg = client.chat.completions.create(
        model=_DEF_MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": sys},
            {"role": "user", "content": user},
        ]
    )
    raw = msg.choices[0].message.content.strip()
    try:
        arr = json.loads(raw)
        if isinstance(arr, list):
            # keep simple alpha words / trim
            cleaned = []
            for k in arr:
                if isinstance(k, str):
                    s = k.strip().lower()
                    if s and s not in cleaned:
                        cleaned.append(s)
            return cleaned[:max_k]
    except Exception:
        pass
    # fallback: naive split
    return [w.strip().lower() for w in raw.split(',') if w.strip()][:max_k]

def analyze_entry(text: str, history: List[Dict]) -> Dict:
    """Analyze a diary entry given short history. Return dict with summary, mood_estimate (0-10), advice."""
    if not text or not text.strip():
        raise AIError("Empty text for analysis")
    client = _client()
    sys = (
        "You are a warm student well-being coach. Analyze the new diary note in context of recent notes. "
        "Return strict JSON with keys: summary (2-3 sentences), mood_estimate (0-10 integer), advice (3-5 short bullet points with practical, kind suggestions)."
    )
    payload = {"entry": text, "recent": [{"created_at": r.get("created_at"), "mood": r.get("mood"), "snippet": (r.get("content") or "")[:240]} for r in history[-5:]]}
    msg = client.chat.completions.create(
        model=_DEF_MODEL,
        temperature=0.5,
        messages=[
            {"role": "system", "content": sys},
            {"role": "user", "content": json.dumps(payload)}
        ]
    )
    raw = msg.choices[0].message.content.strip()
    try:
        data = json.loads(raw)
        # light validation
        data.setdefault("summary", "")
        me = data.get("mood_estimate")
        if not isinstance(me, int):
            data["mood_estimate"] = 5
        if not isinstance(data.get("advice"), list):
            data["advice"] = []
        return data
    except Exception as e:
        raise AIError(f"Bad JSON from model: {raw[:200]}...") from e

