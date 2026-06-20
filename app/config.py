import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load .env only for local development (Render and other platforms inject env vars directly)
load_dotenv()

SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
SUPABASE_SERVICE_KEY: str = os.getenv("SUPABASE_SERVICE_KEY", "")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    raise RuntimeError(
        "Missing SUPABASE_URL or SUPABASE_SERVICE_KEY. "
        "For local: create .env file. For Render: set them in dashboard."
    )

# Service role key (full access on backend)
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

PORT: int = int(os.getenv("PORT", os.getenv("BACKEND_PORT", "8000")))
