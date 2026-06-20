# Deploy TickerTalk Backend to Render.com (Free)

This is the easiest free way to host the FastAPI backend.

**Benefits:**
- No need to run anything on your Windows PC
- Public URL your phone can always reach
- No local IP or "run every time" hassle

**Limitations (Free tier):**
- Service sleeps after ~15 minutes of inactivity
- First request after sleeping takes 20-60 seconds (then fast)
- Fine for testing and development

---

## Step-by-step Deployment

### 1. Prepare your code (already mostly done)

We have:
- `requirements.txt`
- `render.yaml`
- Clean `main.py` and `app/config.py`

### 2. Push the backend to GitHub

**Commands (we will run these one by one after you create the repo):**

First you create the repo on GitHub (see below).

Then we will cd into the `backend` folder and treat it as the root of the new repo (this is simplest).

```powershell
cd C:\Users\srish\market-charcha\backend

git init
git add .
git commit -m "Initial backend ready for deployment"

# Replace the URL with the one from GitHub
git remote add origin https://github.com/tradefeed247/marketcharcha-test.git

git branch -M main
git push -u origin main
```

### 3. Deploy on Render

1. Go to https://render.com and sign up (free) using GitHub.

2. Click **"New +"** → **"Web Service"**

3. Connect your GitHub account and select the `tickertalk-backend` repo.

4. Fill these:
   - **Name**: tickertalk-backend (or whatever)
   - **Region**: Oregon (or Frankfurt)
   - **Branch**: main
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

5. **Add Environment Variables** (very important):
   - Click "Advanced" or "Environment"
   - Add:
     - `SUPABASE_URL` = https://pbvsgqfgvebnmfuzjscw.supabase.co
     - `SUPABASE_SERVICE_KEY` = (paste your full secret key here — sb_secret_...)

6. Click **"Create Web Service"**

Render will build it (takes 1-3 minutes first time).

### 4. Get your public URL

After deploy succeeds, you will see a URL like:

`https://tickertalk-backend-xxxx.onrender.com`

### 5. Update Flutter app

Open this file:
`frontend/lib/services/backend_service.dart`

Change the line:

```dart
const String kBackendBaseUrl = 'http://localhost:8000';
```

To your new URL:

```dart
const String kBackendBaseUrl = 'https://tickertalk-backend-xxxx.onrender.com';
```

Then run `flutter pub get` and restart the app on your phone.

### 6. Test

- Open `https://your-url.onrender.com/docs` in browser → should show Swagger
- Try `/stocks/` 
- Sign in on the app and try creating a debate

---

## Tips

- First time after sleep: be patient (it wakes up)
- To keep it awake during heavy testing, you can hit the /health endpoint occasionally
- When you change code, just `git push` — Render auto-deploys

Let me know at any step if you get stuck.
