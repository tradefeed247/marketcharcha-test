import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load .env only for local development (Render and other platforms inject env vars directly)
load_dotenv()

SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY: str = os.getenv("SUPABASE_SERVICE_KEY", "")

print("=== DEBUG SUPABASE CONFIG ===")
print(f"SUPABASE_URL: {SUPABASE_URL}")
if SUPABASE_SERVICE_KEY:
    print(f"SUPABASE_SERVICE_KEY starts with: {SUPABASE_SERVICE_KEY[:20]}")
    print(f"SUPABASE_SERVICE_KEY length: {len(SUPABASE_SERVICE_KEY)}")
else:
    print("SUPABASE_SERVICE_KEY: EMPTY or None")
print("================================")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError(
        "Missing SUPABASE_URL or SUPABASE_SERVICE_KEY. "
        "For local: create .env file. For Render: set them in dashboard."
    )

# Service role key (full access on backend)
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
except Exception as e:
    print(f"ERROR creating Supabase client: {e}")
    print(f"URL used: {SUPABASE_URL}")
    print(f"Key prefix used: {SUPABASE_SERVICE_KEY[:20] if SUPABASE_SERVICE_KEY else 'None'}")
    raise

PORT: int = int(os.getenv("PORT", os.getenv("BACKEND_PORT", "8000")))
