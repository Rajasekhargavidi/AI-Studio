#!/usr/bin/env bash
set -e
echo "============================================================"
echo " AI Avatar Studio — Modal.com Deployment"
echo "============================================================"

# Install Modal CLI
echo "[1/3] Installing Modal CLI..."
pip install modal --upgrade -q

# Authenticate
echo ""
echo "[2/3] Authenticating with Modal..."
echo "      A browser window will open — sign up / log in (free)."
modal token new

# Deploy
echo ""
echo "[3/3] Deploying to Modal (builds image ~5-10 min first time)..."
cd "$(dirname "$0")/.."
modal deploy backend/modal_app.py

echo ""
echo "============================================================"
echo " Done! Your permanent backend URL is printed above."
echo " Paste it into the Studio's ⚙ Backend settings."
echo "============================================================"
