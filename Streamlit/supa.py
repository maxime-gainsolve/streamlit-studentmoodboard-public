import os
from env_loader import load_env
from supabase import create_client, Client

# Load environment variables from .venv/.env file (with fallback to .env)
load_env()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")

# Alternative method: manually read the .venv/.env file if load_env fails
if not SUPABASE_URL or not SUPABASE_KEY:
    try:
        with open(".venv/.env", "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("SUPABASE_URL="):
                    SUPABASE_URL = line.split("=", 1)[1].strip()
                elif line.startswith("SUPABASE_ANON_KEY="):
                    SUPABASE_KEY = line.split("=", 1)[1].strip()
    except FileNotFoundError:
        # Try fallback to a single .venv file
        try:
            with open(".venv", "r") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("SUPABASE_URL="):
                        SUPABASE_URL = line.split("=", 1)[1].strip()
                    elif line.startswith("SUPABASE_ANON_KEY="):
                        SUPABASE_KEY = line.split("=", 1)[1].strip()
        except FileNotFoundError:
            # Finally, try fallback to .env
            try:
                with open(".env", "r") as f:
                    for line in f:
                        line = line.strip()
                        if line.startswith("SUPABASE_URL="):
                            SUPABASE_URL = line.split("=", 1)[1].strip()
                        elif line.startswith("SUPABASE_ANON_KEY="):
                            SUPABASE_KEY = line.split("=", 1)[1].strip()
            except FileNotFoundError:
                pass
    except Exception as e:
        pass

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL and SUPABASE_ANON_KEY must be set in .venv/.env or .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
