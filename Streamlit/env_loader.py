from pathlib import Path
import os
from dotenv import load_dotenv

_LOADED = False

def load_env():
    global _LOADED
    if _LOADED:
        return
    base = Path(__file__).resolve().parent
    # 1) Your custom location: .venv/.env
    dotvenv_env = base / ".venv" / ".env"
    # 2) Fallback: project root .env
    root_env = base / ".env"
    # 3) Also support a single file named ".venv" at project root
    single_dotvenv_file = base / ".venv"

    if dotvenv_env.exists():
        load_dotenv(dotenv_path=dotvenv_env, override=True)
    elif root_env.exists():
        load_dotenv(dotenv_path=root_env, override=True)
    elif single_dotvenv_file.exists():
        load_dotenv(dotenv_path=single_dotvenv_file, override=True)
    else:
        # Last resort: try default search (won't find your custom path, but harmless)
        load_dotenv(override=True)

    # Manual fallback: explicitly parse a single `.venv` file if critical keys are still missing
    required_keys = ("SUPABASE_URL", "SUPABASE_ANON_KEY")
    if any(os.getenv(k) in (None, "", "None") for k in required_keys):
        if single_dotvenv_file.exists() and single_dotvenv_file.is_file():
            try:
                for line in single_dotvenv_file.read_text().splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip()
                    if key and value:
                        os.environ.setdefault(key, value)
            except Exception:
                # Silent fallback; real errors will surface where vars are required
                pass
    _LOADED = True
