# 🇮🇳 Trade Opportunities API

An AI-powered FastAPI service that analyzes market data and provides trade opportunity insights for specific sectors in India. Powered by **Mistral AI** + **DuckDuckGo Search**.

---

## 🗂️ Project Structure

```
trade-opportunities-api/
├── app/
│   ├── main.py                  # FastAPI app, middleware, routers
│   ├── config.py                # Settings via pydantic-settings
│   ├── auth/
│   │   └── jwt_handler.py       # JWT create/verify, user auth
│   ├── routers/
│   │   ├── auth.py              # POST /auth/login
│   │   └── analyze.py           # GET /analyze/{sector}
│   ├── services/
│   │   ├── search.py            # DuckDuckGo web search
│   │   ├── mistral.py           # Mistral AI analysis
│   │   └── report.py            # Report builder + input validation
│   ├── middleware/
│   │   └── rate_limiter.py      # Per-user rate limiting
│   └── storage/
│       └── session_store.py     # In-memory session tracking
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Get a Free Mistral API Key
👉 https://console.mistral.ai
- Sign up with email
- Go to **API Keys** → **Create new key**
- Free tier: plenty of requests for development

### 2. Clone & Install

```bash
# Clone the repo
git clone https://github.com/your-username/trade-opportunities-api.git
cd trade-opportunities-api

# Create virtual environment
python -m venv venv

# Activate — Windows:
venv\Scripts\activate
# Activate — Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

Edit `.env` and add your key:
```env
MISTRAL_API_KEY=your_actual_key_here
SECRET_KEY=any-long-random-string-here
```

### 4. Run the Server

```bash
uvicorn app.main:app --reload --port 8000
```

- API: **http://localhost:8000**
- Swagger Docs: **http://localhost:8000/docs**
- ReDoc: **http://localhost:8000/redoc**

---

## 📡 API Reference

### Step 1 — Get Demo Credentials
```bash
curl http://localhost:8000/auth/demo-credentials
```

### Step 2 — Login & Get Token
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'
```
Response:
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer",
  "expires_in_minutes": 60
}
```

### Step 3 — Analyze a Sector
```bash
curl http://localhost:8000/analyze/pharmaceuticals \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```
Response:
```json
{
  "sector": "Pharmaceuticals",
  "generated_at": "2026-03-18T10:00:00Z",
  "report": "# 🇮🇳 India Trade Opportunities Report...",
  "metadata": {
    "sources_analyzed": 10,
    "report_length": 4200,
    "word_count": 850,
    "model_used": "Google Mistral"
  },
  "sources": [...]
}
```

### Other Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI |
| POST | `/auth/login` | Get JWT token |
| GET | `/auth/demo-credentials` | Get test credentials |
| GET | `/analyze/{sector}` | **Main endpoint** — trade analysis |
| GET | `/sectors` | List supported sectors |
| GET | `/session/info` | Your usage stats |
| GET | `/admin/stats` | All users stats |

---

## 🔒 Security

| Feature | Implementation |
|---------|----------------|
| Authentication | JWT Bearer tokens (60 min expiry) |
| Rate Limiting | 5 req/min, 50/day per user (in-memory) |
| Input Validation | Pydantic + regex on sector name |
| Password Hashing | bcrypt via passlib |
| CORS | Enabled for all origins |

---

## 🏗️ Architecture

```
Request
  ↓
JWT Auth Check
  ↓
Rate Limit Check (in-memory per user)
  ↓
Input Validation (sector name)
  ↓
DuckDuckGo Web Search (3 queries, 10 results)
  ↓
Mistral AI Analysis (mistral-small-latest)
  ↓
Structured Markdown Report
  ↓
Session Store (record usage)
  ↓
JSON Response
```

---

## 🌍 Supported Sectors

```
pharmaceuticals    technology       agriculture      textiles
automotive         chemicals        electronics      steel
gems               renewable energy food processing  defence
logistics          banking          healthcare
```
Any other sector name is also accepted — these just have optimized search queries.

---

## 📊 Sample Report Structure

```markdown
# 🇮🇳 India Trade Opportunities Report: Pharmaceuticals Sector

## 📊 Executive Summary
## 🌍 Current Market Overview
## 🚀 Top Trade Opportunities
## 📈 Export Potential
## 📥 Import Opportunities
## 🏛️ Government Policies & Schemes
## ⚠️ Risks & Challenges
## 💡 Strategic Recommendations
## 📌 Key Contacts & Resources
```

---

## 🚀 Deploy on Render

1. Push to GitHub
2. Render → New Web Service → Connect repo
3. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Environment Variables:
   - `MISTRAL_API_KEY` = your key
   - `SECRET_KEY` = any long random string

No database needed — fully in-memory! ✅
updated
