# Railway Deploy Instructions — iPhone Upload

## 🎯 Quick Start (5 Minutes)

### Step 1: Get OpenRouter API Key
1. Go to https://openrouter.ai on your iPhone
2. Sign up (free)
3. Go to Settings → API Keys
4. Create New Key
5. Copy the key (save it somewhere)

### Step 2: Upload to Railway
1. Go to https://railway.app on your iPhone
2. Sign in with GitHub
3. Click "New Project"
4. Click "Deploy from GitHub repo"
5. Select your uploaded repo
6. Railway will auto-detect and start building

### Step 3: Set Environment Variable
1. Once deployed, click on your project
2. Click "Variables" tab
3. Click "New Variable"
4. Name: `OPENROUTER_API_KEY`
5. Value: paste your key from Step 1
6. Click "Add"

### Step 4: Wait for Deploy
- Railway will rebuild automatically
- Takes 3-5 minutes
- Watch the "Deployments" tab

### Step 5: Get Your URL
- Click "Settings" tab
- Find "Domains" section
- Copy the `.up.railway.app` URL
- Open it in browser — your app is live!

## 📱 iPhone Upload Method

**Option 1: Via GitHub (Easiest)**
1. Create new repo on GitHub (from iPhone browser)
2. Upload all files from the zip
3. Connect Railway to that repo

**Option 2: Via Railway CLI (Needs Computer)**
```bash
npm install -g @railway/cli
railway login
railway init
railway up
```

## ✅ Files You're Uploading

```
railway-fixed/
├── app.py                 # Backend server
├── scraper.py             # Google Maps scraper
├── callscript.py          # AI script generator
├── emailgen.py            # AI email generator
├── index.html             # Dashboard (auto-renamed)
├── manifest.json          # PWA config
├── service-worker.js      # Offline mode
├── requirements.txt       # Python packages
├── Procfile               # Start command
├── railway.toml           # Railway config
└── nixpacks.toml          # Build config
```

## 🔧 What's Fixed

✅ Gunicorn instead of Flask dev server
✅ Auto-detects Railway's PORT
✅ Healthcheck endpoint at `/health`
✅ Static file serving built-in
✅ API URL auto-switches (local vs production)
✅ Proper error logging
✅ Chromium installation in build
✅ CORS enabled for all origins

## 🐛 If Build Fails

**Check Railway Logs:**
1. Click "Deployments"
2. Click latest deployment
3. View "Build Logs" and "Deploy Logs"

**Common Issues:**

**"Playwright install failed"**
- Fixed in `nixpacks.toml` with `--with-deps`
- If still fails, Railway might need more memory
- Upgrade to Hobby plan ($5/month)

**"Port already in use"**
- Shouldn't happen — we use `$PORT` from Railway
- Check logs to confirm

**"Database not found"**
- SQLite auto-creates on first run
- Check `/health` endpoint works first

**"OpenRouter key invalid"**
- Double-check you copied full key
- No spaces at start/end
- Recreate key if needed

## 💰 Cost

**Railway:**
- Free trial: $5 credit
- Hobby: $5/month (unlimited projects)
- Each project auto-sleeps after 30min inactive
- Wakes up on first request (adds 2-3 sec)

**OpenRouter:**
- Free tier: limited requests/day
- Pay-as-you-go: ~$0.001-0.01 per email/script
- $10 = thousands of generations

## 🎨 Customization

**Change App Name:**
Edit `index.html` line ~22:
```html
<div class="logo-name">Your Name</div>
```

**Change Colors:**
Edit CSS variables in `index.html` around line 14

**Add Your Logo:**
Upload `icon-192.png` and `icon-512.png` to repo

## 📊 Monitoring

**Railway Dashboard Shows:**
- CPU usage
- Memory usage
- Request count
- Deployment status
- Logs (real-time)

**To view logs:**
```bash
railway logs
```

Or in Railway dashboard → Deployments → Click deployment → Logs

## 🔄 Updates

**When you change code:**
1. Upload new files to GitHub
2. Railway auto-redeploys
3. Takes 2-3 minutes
4. No downtime

**Or via CLI:**
```bash
railway up
```

## ✨ Success Check

After deploy, test these:
1. `https://your-url.railway.app` → Dashboard loads
2. `https://your-url.railway.app/health` → Returns `{"status":"healthy"}`
3. Click Search → Enter city → Should work

If all 3 work: **YOU'RE LIVE!** 🎉
