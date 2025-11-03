# iOS App Deployment Guide

## Problem
Your current setup requires:
1. Running Flask server on your PC
2. Manually entering IP address
3. Both devices on same WiFi network

This doesn't work for a standalone iOS app.

## Solution: Cloud Backend Deployment

Deploy your Flask backend to a cloud service so it's accessible from anywhere, anytime.

---

## Option 1: Render (Recommended - Free Tier)

### Step 1: Prepare Your Backend

All necessary files have been created:
- `requirements.txt` - Python dependencies
- `Procfile` - Deployment configuration
- `render.yaml` - Render-specific config

### Step 2: Create Render Account

1. Go to https://render.com
2. Sign up with GitHub (recommended)
3. Verify your email

### Step 3: Deploy Backend

#### Method A: GitHub (Recommended)

1. **Create GitHub Repository:**
   ```bash
   cd "c:\Users\Ghassen\Downloads\Nouveau dossier"
   git init
   git add app.py requirements.txt Procfile render.yaml
   git commit -m "Initial backend deployment"
   ```

2. **Push to GitHub:**
   - Create new repository on GitHub
   - Follow GitHub's instructions to push your code

3. **Deploy on Render:**
   - Go to Render Dashboard
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect settings from `render.yaml`
   - Click "Create Web Service"

#### Method B: Direct Upload

1. Go to Render Dashboard
2. Click "New +" → "Web Service"
3. Choose "Deploy from Git"
4. Connect repository or upload files
5. Configure:
   - **Name:** sidemen-audio-downloader
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
6. Add environment variable:
   - Key: `PYTHON_VERSION`
   - Value: `3.11.0`
7. Click "Create Web Service"

### Step 4: Install FFmpeg on Render

Render's free tier doesn't include FFmpeg by default. You need to add a build script.

Update your `render.yaml`:
```yaml
services:
  - type: web
    name: sidemen-audio-downloader
    env: python
    buildCommand: |
      apt-get update
      apt-get install -y ffmpeg
      pip install -r requirements.txt
    startCommand: "gunicorn app:app"
```

Or add this to your repository as `build.sh`:
```bash
#!/bin/bash
apt-get update
apt-get install -y ffmpeg
pip install -r requirements.txt
```

### Step 5: Get Your Backend URL

After deployment completes:
- Your backend URL will be: `https://sidemen-audio-downloader.onrender.com`
- Or: `https://your-chosen-name.onrender.com`
- Copy this URL!

### Step 6: Update Frontend

Open `app/(tabs)/index.tsx` and update:

```typescript
const CLOUD_BACKEND_URL = 'https://your-app-name.onrender.com'; // Your Render URL
const USE_CLOUD_BACKEND = true; // Set to true
```

### Step 7: Test

1. Start your Expo app:
   ```bash
   cd "c:\Users\Ghassen\Downloads\Nouveau dossier\SidemenAudioDownloader"
   npx expo start
   ```

2. Open on your iPhone
3. App should automatically connect to cloud backend
4. Search and download should work!

---

## Option 2: Railway (Alternative - Free Tier)

### Steps:

1. **Sign up:** https://railway.app
2. **Create New Project** → "Deploy from GitHub"
3. **Connect Repository**
4. **Configure:**
   - Add `requirements.txt` and `Procfile`
   - Railway auto-detects Python
5. **Add FFmpeg:**
   - Go to Settings → Add Variable
   - Key: `NIXPACKS_APT_PKGS`
   - Value: `ffmpeg`
6. **Deploy**
7. **Get URL:** Copy from Railway dashboard
8. **Update Frontend:** Same as Render step 6

---

## Option 3: Heroku (Paid - $5/month minimum)

### Steps:

1. **Install Heroku CLI:**
   ```bash
   npm install -g heroku
   ```

2. **Login:**
   ```bash
   heroku login
   ```

3. **Create App:**
   ```bash
   cd "c:\Users\Ghassen\Downloads\Nouveau dossier"
   heroku create sidemen-audio-downloader
   ```

4. **Add FFmpeg Buildpack:**
   ```bash
   heroku buildpacks:add --index 1 https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git
   heroku buildpacks:add --index 2 heroku/python
   ```

5. **Deploy:**
   ```bash
   git init
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

6. **Get URL:** `https://sidemen-audio-downloader.herokuapp.com`

---

## Building iOS App

### Option A: Expo Go (Testing Only)

**Current setup - No deployment needed:**
- Install Expo Go on iPhone
- Scan QR code
- Works for testing only

### Option B: Standalone iOS App (Production)

#### Using EAS Build (Expo Application Services)

1. **Install EAS CLI:**
   ```bash
   npm install -g eas-cli
   ```

2. **Login to Expo:**
   ```bash
   eas login
   ```

3. **Configure Project:**
   ```bash
   cd "c:\Users\Ghassen\Downloads\Nouveau dossier\SidemenAudioDownloader"
   eas build:configure
   ```

4. **Build for iOS:**
   ```bash
   eas build --platform ios
   ```

5. **Choose Build Type:**
   - **Development Build:** For testing (can install on your device)
   - **Production Build:** For App Store submission

6. **Install on iPhone:**
   - After build completes, you'll get a download link
   - Open link on iPhone
   - Install the app
   - Trust the developer certificate in Settings

#### Requirements for App Store:
- Apple Developer Account ($99/year)
- App Store Connect setup
- App icons and screenshots
- Privacy policy
- App review submission

---

## Recommended Setup for You

### For Development & Personal Use:

1. **Backend:** Deploy to Render (Free)
   - Always accessible
   - No PC needed
   - Free tier limitations:
     - Spins down after 15 min inactivity
     - Takes ~30 seconds to wake up
     - 750 hours/month free

2. **Frontend:** Use Expo Go
   - Quick testing
   - No build process
   - Update instantly

### For Production (App Store):

1. **Backend:** Upgrade Render to paid ($7/month)
   - Always running
   - No spin-down
   - Better performance

2. **Frontend:** EAS Build
   - Standalone app
   - Submit to App Store
   - Professional distribution

---

## Cost Breakdown

### Free Option:
- ✅ Render Free Tier: $0
- ✅ Expo Go: $0
- ⚠️ Limitations: Backend spins down, testing only

### Minimal Cost:
- Render Starter: $7/month
- Expo Go: $0
- ✅ Always-on backend, testing on your device

### Full Production:
- Render Starter: $7/month
- Apple Developer: $99/year
- EAS Build: Free (limited) or $29/month (unlimited)
- ✅ App Store ready

---

## Quick Start (Recommended Path)

### Today:
1. Deploy backend to Render (Free) - 15 minutes
2. Update frontend with Render URL - 2 minutes
3. Test with Expo Go - Works immediately!

### Later (If you want App Store):
1. Get Apple Developer account
2. Build with EAS
3. Submit to App Store

---

## Troubleshooting

### Backend Issues:

**"Application Error" on Render:**
- Check logs in Render dashboard
- Verify FFmpeg installed
- Check `requirements.txt` versions

**"Module not found" errors:**
- Add missing package to `requirements.txt`
- Redeploy

**Slow first request:**
- Free tier spins down after inactivity
- First request wakes it up (~30 seconds)
- Upgrade to paid tier for always-on

### Frontend Issues:

**"Could not connect to cloud backend":**
- Verify backend URL is correct
- Check backend is running on Render
- Test backend URL in browser

**Search not working:**
- Check Render logs for errors
- Verify yt-dlp is installed
- Test with simple search first

---

## Next Steps

1. **Deploy Backend Now:**
   - Go to https://render.com
   - Sign up and deploy
   - Get your URL

2. **Update Frontend:**
   - Change `CLOUD_BACKEND_URL` to your Render URL
   - Set `USE_CLOUD_BACKEND = true`

3. **Test:**
   - Run `npx expo start`
   - Open on iPhone with Expo Go
   - Search and download!

4. **Optional - Build Standalone App:**
   - Follow EAS Build instructions
   - Install on iPhone without Expo Go

---

## Support

If you encounter issues:
1. Check Render logs for backend errors
2. Check Expo console for frontend errors
3. Verify backend URL is accessible in browser
4. Test backend endpoints with Postman/curl

Common URLs to test:
- `https://your-app.onrender.com/` - Should return "API is running"
- `https://your-app.onrender.com/api/search?q=test` - Should return search results
