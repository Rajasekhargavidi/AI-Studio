# Deploy Guide — Vercel + Modal

> Complete step-by-step to get the app live in ~20 minutes (most of that is Modal's first image build).

---

## What you need

| Account | URL | Cost |
|---------|-----|------|
| **GitHub** | github.com | Free |
| **Vercel** | vercel.com | Free (Hobby plan) |
| **Modal** | modal.com | Free ($30/month credits — ~60 h GPU) |

---

## Step 1 — Push the project to GitHub

On a machine that has Git + Python:

```bash
cd C:\Users\rgavidi\Studio\ai-avatar-studio

git init
git add .
git commit -m "feat: initial AI avatar studio"

# Create a new repo at github.com/new, then:
git remote add origin https://github.com/YOUR_USERNAME/ai-avatar-studio.git
git push -u origin main
```

> **Windows tip:** Git is already installed on your machine. Open a regular terminal or Git Bash.

---

## Step 2 — Deploy frontend to Vercel

1. Go to **[vercel.com/new](https://vercel.com/new)**
2. Click **Import Git Repository** → connect your GitHub account → select `ai-avatar-studio`
3. Vercel auto-detects Next.js — click **Deploy** (no config needed)
4. Your frontend is live at `https://ai-avatar-studio-xxx.vercel.app`

**Optional — set backend URL at build time** (so users don't need to paste the URL):  
In Vercel → Project → Settings → Environment Variables:
```
NEXT_PUBLIC_BACKEND_URL = https://YOUR-ORG--ai-avatar-studio-avatarbackend-web.modal.run
```
(Fill in after Step 3.)

---

## Step 3 — Deploy backend to Modal

You need Python on the machine where you run this. Use a personal laptop, WSL, or any machine.

```bash
# Install Modal CLI
pip install modal

# Log in (opens browser)
modal token new

# Deploy  (~5-10 min first time — builds the Docker image)
cd C:\Users\rgavidi\Studio\ai-avatar-studio
modal deploy backend/modal_app.py
```

Modal prints something like:
```
✓ Created web endpoint ai-avatar-studio-avatarbackend-web
  → https://your-org--ai-avatar-studio-avatarbackend-web.modal.run
```

**Copy that URL.** That is your permanent backend URL.

---

## Step 4 — Connect frontend to backend

**Option A — in the UI (fastest)**
1. Open your Vercel frontend URL
2. Click the **⚙ Backend** button in the top-right of the Studio
3. Paste the Modal URL → **Save & Connect** → green dot = ready

**Option B — set it once in Vercel env vars**
1. Vercel → Project → Settings → Environment Variables
2. Add: `NEXT_PUBLIC_BACKEND_URL` = `https://your-org--...modal.run`
3. Redeploy (Vercel → Deployments → Redeploy)
4. No URL pasting needed going forward

---

## Step 5 — Set up auto-deploy (CI/CD)

After both accounts are connected, every `git push main` can auto-deploy both frontend and backend.

Add these secrets to your GitHub repo (Settings → Secrets → Actions):

| Secret | Where to get it |
|--------|----------------|
| `VERCEL_TOKEN` | vercel.com → Account Settings → Tokens |
| `MODAL_TOKEN_ID` | `modal token new` output, or modal.com → Settings → Tokens |
| `MODAL_TOKEN_SECRET` | same as above |

The workflow file is already at `.github/workflows/deploy.yml`.

---

## First run notes

| Event | What happens | Time |
|-------|-------------|------|
| First `modal deploy` | Builds Docker image (clones SadTalker, installs TTS, etc.) | ~8-10 min |
| First video generation | Downloads SadTalker checkpoints + XTTS-v2 weights to volume | ~15-20 min |
| Subsequent videos | Models already cached in Modal Volume | ~2-5 min per video |
| Warm container | Stays alive between requests | 0 cold start |
| Container restart | Restores from volume cache | ~1 min |

---

## Modal cost estimate

| Activity | GPU time | Cost |
|----------|----------|------|
| Free credits | — | $30/month |
| 1 video (Minimal Pro, 30s script) | ~3 min T4 | ~$0.03 |
| 10 videos / week | ~30 min T4 | ~$0.30 |
| Free credits cover | — | **~1000 videos/month** |

T4 rate: ~$0.59/hour (billed per second; free $30 = ~50 GPU-hours).

---

## Troubleshooting

**"SadTalker failed"** — first run hasn't downloaded checkpoints yet. Wait for the first video to fully generate (progress will show "Generating lipsync").

**"TTS not loaded"** — XTTS-v2 didn't load. Check Modal logs: `modal logs ai-avatar-studio`. Try redeploying.

**CORS error in browser** — make sure the Modal URL in BackendConfig doesn't have a trailing slash.

**Job stuck at 0%** — Modal container may have restarted. The job store is in-memory and resets on restart. Submit the job again.

**"Output file missing"** after restart — outputs are in the Modal Volume and persist. But the in-memory job store is cleared. Future fix: persist job state to Modal Dict.
