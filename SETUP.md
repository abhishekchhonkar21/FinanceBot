# 🚀 Detailed Setup Guide

This guide walks you through setting up the Finance Manager AI step-by-step.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Google Cloud Setup](#google-cloud-setup)
3. [MongoDB Setup](#mongodb-setup)
4. [AI Provider Setup](#ai-provider-setup)
5. [Local Installation](#local-installation)
6. [Deployment](#deployment)

---

## Prerequisites

### Required
- Python 3.9 or higher
- A Google account
- Basic command line knowledge

### Optional (for deployment)
- Docker
- A domain name
- VPS/Cloud hosting

---

## Google Cloud Setup

### Step 1: Create Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Click "Select a project" > "New Project"
3. Name it "Finance Manager AI"
4. Click "Create"

### Step 2: Enable Google Sheets API

1. In the Google Cloud Console, go to "APIs & Services" > "Library"
2. Search for "Google Sheets API"
3. Click on it and press "Enable"

### Step 3: Create Service Account

1. Go to "IAM & Admin" > "Service Accounts"
2. Click "Create Service Account"
3. Name: `finance-manager-bot`
4. Description: `Bot for managing finance spreadsheet`
5. Click "Create and Continue"
6. Skip role assignment (click Continue)
7. Click "Done"

### Step 4: Create Service Account Key

1. Click on the service account you just created
2. Go to "Keys" tab
3. Click "Add Key" > "Create new key"
4. Choose "JSON" format
5. Click "Create"
6. **Save this file as `service-account.json` in your project folder**
7. **IMPORTANT**: Keep this file secure, never commit to Git!

### Step 5: Create Your Spreadsheet

1. Go to [Google Sheets](https://sheets.google.com)
2. Create a new blank spreadsheet
3. Name it "My Finance Manager"
4. **Share the spreadsheet**:
   - Click "Share" button
   - Open your `service-account.json` file
   - Find the "client_email" field (looks like: `xyz@project-id.iam.gserviceaccount.com`)
   - Paste this email in the share dialog
   - Give it "Editor" permissions
   - Uncheck "Notify people"
   - Click "Share"
5. **Get Spreadsheet ID**:
   - Look at your browser URL
   - URL format: `https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit`
   - Copy the `SPREADSHEET_ID` part
   - Save this for configuration

---

## MongoDB Setup

### Step 1: Create Atlas Account

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register)
2. Sign up with Google or email
3. Choose the **FREE** tier (M0)

### Step 2: Create Cluster

1. After signup, you'll be asked to create a cluster
2. Choose:
   - **Cloud Provider**: AWS
   - **Region**: Choose closest to you (e.g., Mumbai for India)
   - **Cluster Tier**: M0 Sandbox (FREE)
3. Click "Create Cluster"
4. Wait 3-5 minutes for cluster to deploy

### Step 3: Database Access

1. Go to "Database Access" in left sidebar
2. Click "Add New Database User"
3. Choose "Password" authentication
4. Username: `finance_admin`
5. Password: Click "Autogenerate Secure Password" and **SAVE IT**
6. Database User Privileges: "Read and write to any database"
7. Click "Add User"

### Step 4: Network Access

1. Go to "Network Access" in left sidebar
2. Click "Add IP Address"
3. For development: Click "Allow Access from Anywhere" (0.0.0.0/0)
   - ⚠️ For production, use your specific IP
4. Click "Confirm"

### Step 5: Get Connection String

1. Go to "Database" in left sidebar
2. Click "Connect" on your cluster
3. Choose "Connect your application"
4. Driver: Python, Version: 3.12 or later
5. Copy the connection string
6. It looks like: `mongodb+srv://finance_admin:<password>@cluster0.xxxxx.mongodb.net/`
7. Replace `<password>` with the password you saved earlier
8. Save this connection string for configuration

---

## AI Provider Setup

### Option A: Google Gemini (Recommended)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy and save the API key
5. **Free tier**: 60 requests per minute

### Option B: Grok (Alternative)

1. Go to [x.AI Console](https://console.x.ai)
2. Sign up / Sign in
3. Navigate to API Keys section
4. Create a new API key
5. Copy and save the API key

---

## Local Installation

### Step 1: Clone/Download Project

```bash
# If using Git
git clone <repository-url>
cd finance-manager-ai

# Or download and extract ZIP
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Open `.env` in a text editor and fill in:

```env
# AI Provider (choose one)
LLM_PROVIDER=gemini

# Paste your Gemini API key here
GEMINI_API_KEY=AIzaSy...

# MongoDB - paste your connection string
MONGODB_URI=mongodb+srv://finance_admin:your_password@cluster0.xxxxx.mongodb.net

# Google Sheets - paste your spreadsheet ID
GOOGLE_SHEETS_SPREADSHEET_ID=1BxiMVs0XRA5nFMdKvBd...

# Path to your service account JSON
GOOGLE_APPLICATION_CREDENTIALS=./service-account.json

# Generate a random secret key
SECRET_KEY=your-random-secret-key-change-this
```

3. Place your `service-account.json` file in the project root

### Step 5: Test Configuration

```bash
# Test the backend
python main.py
```

You should see:
```
🚀 Finance Manager AI v1.0.0 started
📊 Provider: GEMINI
💾 MongoDB: Connected
📄 Google Sheets: Ready
```

Press `Ctrl+C` to stop.

### Step 6: Run the Application

**Terminal 1 - Backend:**
```bash
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
python -m http.server 3000
```

**Access:**
- Open browser to: http://localhost:3000
- Try saying: "I spent 100 on food today"

---

## Deployment

### Option 1: Railway (Easiest)

1. Create account at [Railway.app](https://railway.app)
2. Create new project
3. Add GitHub repo or upload code
4. Add environment variables from `.env`
5. Deploy!

### Option 2: Render

1. Create account at [Render.com](https://render.com)
2. Create new Web Service
3. Connect your GitHub repo
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables
7. Deploy!

### Option 3: Docker

```bash
# Build image
docker build -t finance-manager .

# Run container
docker run -p 8000:8000 --env-file .env finance-manager
```

---

## Verification Checklist

After setup, verify:

- [ ] Backend runs without errors
- [ ] Frontend loads in browser
- [ ] Can send a test message
- [ ] Google Sheets gets updated with test transaction
- [ ] MongoDB stores conversation
- [ ] Insights panel shows data

---

## Common Issues

### "ModuleNotFoundError"
```bash
# Make sure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### "Service account not found"
- Check `service-account.json` is in project root
- Verify path in `.env` is correct
- Don't commit this file to Git!

### "Permission denied" on Google Sheets
- Verify you shared the sheet with service account email
- Check the email in `service-account.json` > `client_email`

### "MongoDB connection timeout"
- Check your connection string has correct password
- Verify IP whitelist in MongoDB Atlas includes your IP
- Try "Allow Access from Anywhere" for testing

### Frontend can't connect to backend
- Check backend is running on port 8000
- Update `API_BASE_URL` in `app.js` if needed
- Check CORS settings in `main.py`

---

## Next Steps

1. ✅ Complete setup
2. 📝 Create your first transaction
3. 💰 Set your first budget
4. 🎯 Add a savings goal
5. 📊 Check your insights
6. 🚀 Customize for your needs

Need help? Check the main README.md or open an issue!
