# Railway Deployment Error Fix

## The Problem
Railway couldn't find `pip` during build.

## The Solution
I've created a **simplified setup** that Railway handles better.

## New Files Added:
- `runtime.txt` - Tells Railway to use Python 3.11.6
- `start.sh` - Installs Chromium then starts server
- `.railwayignore` - Excludes junk files

## Updated Files:
- `Procfile` - Now runs start.sh
- `railway.json` - Simplified config

## 🚀 Deploy Steps (Same as Before)

### Option 1: GitHub (Recommended)
1. Create new GitHub repo
2. Upload ALL files from this zip
3. Railway → New Project → Deploy from GitHub
4. Select your repo
5. Add variable: `OPENROUTER_API_KEY=your_key`
6. Wait 3-5 minutes
7. Done!

### Option 2: Railway CLI
```bash
# Install CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
cd railway-fixed
railway init
railway up
```

## After Deploy:

1. Go to Railway dashboard
2. Click "Variables"
3. Add: `OPENROUTER_API_KEY` = your key from openrouter.ai
4. Railway auto-redeploys
5. Check `https://your-app.railway.app/health`
6. Should return: `{"status":"healthy"}`

## If Build Still Fails:

**Try Render.com instead** (often easier):
1. Go to render.com
2. New → Web Service
3. Connect GitHub repo
4. Runtime: Python 3
5. Build command: `pip install -r requirements.txt && playwright install chromium`
6. Start command: `gunicorn app:app --bind 0.0.0.0:$PORT`
7. Add env var: `OPENROUTER_API_KEY`
8. Deploy!

Render is free tier and often more reliable for Python apps.

## Success Check:
✅ `https://your-url/health` returns JSON
✅ `https://your-url/` shows dashboard
✅ Backend status shows "connected"
