#!/bin/bash

echo "🚀 Deploying Women Safety App..."

# Deploy frontend to Vercel
echo "📦 Deploying frontend to Vercel..."
cd women-safety-app/frontend
vercel --prod
cd ../..

# Note: Backend deployment requires manual setup on Render
echo "🔧 Backend deployment:"
echo "1. Go to https://render.com"
echo "2. Create account and connect GitHub repo"
echo "3. Create Web Service with:"
echo "   - Build Command: pip install -r women-safety-app/backend/requirements.txt"
echo "   - Start Command: cd women-safety-app/backend && python start.py"
echo "4. Get the backend URL"
echo "5. Update frontend to use backend URL"

echo "✅ Frontend deployed! Backend needs manual Render setup."
