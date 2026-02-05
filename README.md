# Agentic Honey-Pot API 🕵️

AI-powered honeypot system that detects scam messages, engages scammers autonomously, and extracts intelligence.

## 🎯 Features

- ✅ **Scam Detection**: Uses Google Gemini AI to detect various scam types
- ✅ **Autonomous Engagement**: AI agent maintains human-like conversations
- ✅ **Intelligence Extraction**: Extracts bank accounts, UPI IDs, phone numbers, and phishing links
- ✅ **Multi-turn Conversations**: Handles complex back-and-forth engagements
- ✅ **Automatic Callbacks**: Reports results to GUVI evaluation platform
- ✅ **REST API**: Production-ready FastAPI application

## 🚀 Quick Start

### 1. Get Your Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key

### 2. Clone/Download This Code

```bash
cd honeypot-api
```

### 3. Set Up Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your keys
nano .env  # or use any text editor
```

**Update these values in `.env`:**
```
GEMINI_API_KEY=your-actual-gemini-api-key
API_SECRET_KEY=your-secure-random-key
```

### 4. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 5. Run Locally (Test)

```bash
uvicorn app.main:app --reload
```

Visit: http://localhost:8000/docs to see API documentation

### 6. Test the API

```bash
curl -X POST http://localhost:8000/api/message \
  -H "x-api-key: your-secure-random-key" \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "test-123",
    "message": {
      "sender": "scammer",
      "text": "Your bank account will be blocked today. Verify immediately at bit.ly/verify123",
      "timestamp": "2026-01-21T10:15:30Z"
    },
    "conversationHistory": [],
    "metadata": {
      "channel": "SMS",
      "language": "English",
      "locale": "IN"
    }
  }'
```

## 🌐 Deploy to Railway (Free Hosting)

### Option 1: Deploy from GitHub (Recommended)

1. **Push code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/honeypot-api.git
   git push -u origin main
   ```

2. **Deploy on Railway**
   - Go to [railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway will auto-detect the Procfile

3. **Add Environment Variables**
   - Go to your project → Variables
   - Add:
     - `GEMINI_API_KEY` = your-gemini-key
     - `API_SECRET_KEY` = your-secret-key
     - `ENVIRONMENT` = production

4. **Get Your Public URL**
   - Go to Settings → Generate Domain
   - Copy the URL (e.g., `https://your-app.railway.app`)

### Option 2: Deploy using Railway CLI

```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize
railway init

# Add environment variables
railway variables set GEMINI_API_KEY=your-key
railway variables set API_SECRET_KEY=your-secret

# Deploy
railway up

# Get domain
railway domain
```

## 🌐 Deploy to Render (Alternative)

1. Go to [render.com](https://render.com)
2. New → Web Service
3. Connect your GitHub repository
4. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add Environment Variables:
   - `GEMINI_API_KEY`
   - `API_SECRET_KEY`
6. Deploy

## 📡 API Endpoints

### POST /api/message
Main endpoint for processing scam messages.

**Headers:**
```
x-api-key: your-secret-api-key
Content-Type: application/json
```

**Request Body:**
```json
{
  "sessionId": "unique-session-id",
  "message": {
    "sender": "scammer",
    "text": "Message text",
    "timestamp": "2026-01-21T10:15:30Z"
  },
  "conversationHistory": [],
  "metadata": {
    "channel": "SMS",
    "language": "English",
    "locale": "IN"
  }
}
```

**Response:**
```json
{
  "status": "success",
  "scamDetected": true,
  "response": {
    "text": "Agent's response",
    "timestamp": "2026-01-21T10:16:00Z"
  },
  "engagementMetrics": {
    "engagementDurationSeconds": 120,
    "totalMessagesExchanged": 5
  },
  "extractedIntelligence": {
    "bankAccounts": ["SBIN0001234"],
    "upiIds": ["scammer@paytm"],
    "phishingLinks": ["http://bit.ly/verify123"],
    "phoneNumbers": ["+919876543210"],
    "suspiciousKeywords": ["blocked", "verify", "immediately"]
  },
  "agentNotes": "Scam detected: BANK_FRAUD"
}
```

### GET /api/health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-21T10:15:30.123456",
  "active_sessions": 5
}
```

### GET /api/sessions/{session_id}
Get session information (requires API key).

## 🧪 Testing

### Test Scam Detection

```python
import requests

url = "https://your-app.railway.app/api/message"
headers = {
    "x-api-key": "your-secret-key",
    "Content-Type": "application/json"
}

# Test 1: Bank Fraud
data = {
    "sessionId": "test-001",
    "message": {
        "sender": "scammer",
        "text": "Your bank account will be blocked today. Verify KYC immediately.",
        "timestamp": "2026-01-21T10:00:00Z"
    },
    "conversationHistory": [],
    "metadata": {"channel": "SMS", "language": "English", "locale": "IN"}
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

### Test Multi-turn Conversation

```python
# Turn 1
response1 = requests.post(url, json={
    "sessionId": "test-002",
    "message": {
        "sender": "scammer",
        "text": "Urgent: Your UPI cashback of ₹5000 is pending. Share your UPI ID.",
        "timestamp": "2026-01-21T10:00:00Z"
    },
    "conversationHistory": []
}, headers=headers)

# Turn 2 (include history)
response2 = requests.post(url, json={
    "sessionId": "test-002",
    "message": {
        "sender": "scammer",
        "text": "Please share quickly, offer expires today!",
        "timestamp": "2026-01-21T10:02:00Z"
    },
    "conversationHistory": [
        {
            "sender": "scammer",
            "text": "Urgent: Your UPI cashback of ₹5000 is pending. Share your UPI ID.",
            "timestamp": "2026-01-21T10:00:00Z"
        },
        {
            "sender": "user",
            "text": response1.json()["response"]["text"],
            "timestamp": "2026-01-21T10:01:00Z"
        }
    ]
}, headers=headers)
```

## 📊 How It Works

```
1. GUVI sends scam message → API receives it
                               ↓
2. Gemini AI analyzes → Scam detected?
                               ↓
3. If YES → Activate AI Agent
                               ↓
4. Agent generates human-like response
                               ↓
5. Extract intelligence (bank accounts, UPI IDs, etc.)
                               ↓
6. Continue conversation until completion
                               ↓
7. Send final report to GUVI callback endpoint
```

## 🔧 Configuration

Edit `app/config.py` to modify:
- Maximum messages per session (default: 25)
- Minimum messages for completion (default: 10)
- Session timeout (default: 30 minutes)
- Gemini model (default: gemini-1.5-flash)

## 🐛 Troubleshooting

### Error: "Invalid API key"
- Check that `GEMINI_API_KEY` is set correctly in `.env`
- Verify the key is active in Google AI Studio

### Error: "Module not found"
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

### Deployment fails
- Check Railway/Render logs
- Verify all environment variables are set
- Ensure `Procfile` is in root directory

### Callback not working
- Check GUVI endpoint URL is correct
- Verify network connectivity
- Check Railway/Render logs for callback errors

## 📝 Project Structure

```
honeypot-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration
│   ├── models.py            # Pydantic models
│   ├── api/
│   │   ├── __init__.py
│   │   └── endpoints.py     # API routes
│   ├── core/
│   │   ├── __init__.py
│   │   ├── auth.py          # Authentication
│   │   ├── session.py       # Session management
│   │   └── gemini_client.py # Gemini API wrapper
│   └── services/
│       ├── __init__.py
│       ├── intelligence_extractor.py
│       └── callback_handler.py
├── requirements.txt
├── .env.example
├── .gitignore
├── Procfile
└── README.md
```

## 🎓 Key Features Explained

### Scam Detection
- Uses advanced Gemini AI prompts
- Detects urgency tactics, threats, phishing attempts
- Confidence scoring for accuracy

### AI Agent
- Maintains believable persona
- Adapts responses based on conversation stage
- Uses natural language with typos/informal tone
- Extracts maximum intelligence without revealing detection

### Intelligence Extraction
- Regex patterns for structured data
- AI-powered extraction for complex patterns
- Combines both methods for accuracy
- Deduplicates and validates extracted data

### Automatic Callbacks
- Sends results when engagement completes
- Retry logic for reliability
- Structured reporting to GUVI platform

## 🏆 Evaluation Criteria

Your solution will be evaluated on:
1. **Scam Detection Accuracy** (30%) - How well it identifies scams
2. **Engagement Quality** (30%) - How human-like the conversations are
3. **Intelligence Extraction** (25%) - Quality and accuracy of extracted data
4. **System Reliability** (15%) - API uptime and callback success rate

## 📞 Support

If you encounter issues:
1. Check the logs in Railway/Render dashboard
2. Verify all environment variables are set
3. Test locally first before deploying
4. Review the API documentation at `/docs`

## 🎯 Submission

Submit to GUVI:
1. Your public API URL (e.g., `https://your-app.railway.app`)
2. Your API key for testing

Example submission:
```
API URL: https://honeypot-scam-detection.railway.app
API Key: your-secret-api-key-here
```

## 📄 License

MIT License - Feel free to modify and use for the hackathon!

---

**Built with ❤️ using FastAPI and Google Gemini AI**
