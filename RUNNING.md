# Running the TickerTalk FastAPI Backend

## 1. Setup (one time)

```powershell
cd backend

# Create virtual environment (recommended)
python -m venv .venv

# Activate it (PowerShell)
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

## 2. Configure environment

```powershell
# Copy the example
Copy-Item .env.example .env
```

Edit `.env` and set:

```
SUPABASE_URL=https://pbvsgqfgvebnmfuzjscw.supabase.co
SUPABASE_SERVICE_KEY=sb_secret_xxxxxxxxxxxxxxxxxxxxxx   # <-- your full secret key
```

> Never commit `.env` to git.

## 3. Run the server

With venv activated:

```powershell
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or directly:

```powershell
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit http://localhost:8000/docs  → interactive Swagger UI (great for testing)

## 4. Important for phone testing

- When running the app on your **real Android phone**, `localhost` won't work.
- Find your Windows machine's local IP:
  ```powershell
  ipconfig
  ```
  Look for IPv4 under your Wi-Fi / Ethernet (e.g. 192.168.1.105)

- Then in Flutter code (we'll configure), use `http://192.168.1.105:8000`

- Make sure your phone and PC are on the **same Wi-Fi**.

For Android Emulator use `http://10.0.2.2:8000`

## 5. Current endpoints

- GET  `/` and `/health`
- GET  `/stocks/`                → list all stocks
- GET  `/stocks/sectors`         → list all sectors
- GET  `/debates/`               → public debate feed
- POST `/debates/`               → create debate (requires Bearer token)
- GET  `/profiles/me`            → current user profile (requires Bearer token)

All endpoints are also documented at `/docs`

## Next integration steps (done)

The Flutter app has been updated:

- Real email **Sign In / Sign Up** in the login screen (uses Supabase directly)
- Stocks now loaded from backend in Create Debate
- Debates feed + creation routed through the FastAPI backend
- Added `http` package

### Quick test flow

1. Start backend (`python -m uvicorn main:app --reload`)
2. `cd frontend && flutter pub get`
3. Run the app on your phone: `flutter run`
4. Sign in with the email + password of the user you created in Supabase dashboard
5. Tap the + FAB → pick a stock (loaded from backend) → post
6. It should save through the backend and appear on the home feed

**Tip**: If using a real phone, change `kBackendBaseUrl` in `lib/services/backend_service.dart` to your PC's IP (e.g. `http://192.168.1.105:8000`).
