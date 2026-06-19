# 🛡️ Veritas — AI Fake News Detection System
### Sri Lanka COVID-19 & Healthcare Misinformation Detection Platform

---

## 📋 Project Overview

Veritas is a full-stack AI-powered fake news detection system focused on Sri Lankan COVID-19 and healthcare misinformation. It combines trained machine learning models with Claude AI explanations for comprehensive news analysis.

---

## 📁 Project Structure

```
veritas/
├── fakenews-backend/          # Node.js + Express API
│   ├── server.js              # Main server entry point
│   ├── .env.example           # Environment variables template
│   ├── routes/
│   │   ├── auth.js            # JWT authentication
│   │   ├── analyze.js         # ML prediction + AI explanation
│   │   ├── news.js            # Live news + fact check APIs
│   │   ├── reports.js         # Report management
│   │   ├── admin.js           # User management
│   │   └── stats.js           # Dashboard statistics
│   ├── models/
│   │   ├── best_model.pkl     # Trained ML model (Random Forest)
│   │   └── metadata.json      # Model performance metrics
│   └── scripts/
│       └── train.py           # ML training script
│
└── veritas-app.html           # 🌐 Frontend (single-file React-like app)
```

---

## 🤖 ML Model Results

| Model | Accuracy | Precision | Recall | F1 Score |
|-------|----------|-----------|--------|----------|
| Naive Bayes | 78.10% | 78.96% | 78.10% | 76.07% |
| Logistic Regression | 78.92% | 78.67% | 78.92% | 77.86% |
| SVM | 77.45% | 76.92% | 77.45% | 76.98% |
| **Random Forest ⭐** | **80.39%** | **80.43%** | **80.39%** | **79.34%** |

### Dataset Stats
- **Total records:** 3,060 (after deduplication)
- **Training set:** 2,448 records
- **Test set:** 612 records
- **Fake news:** 1,045 records (label=0)
- **Real news:** 2,015 records (label=1)
- **Subcategories:** true / false news / partially false

---

## 🚀 Quick Start

### Option A — Frontend Only (Zero Setup)
Open `veritas-app.html` directly in your browser. The app works standalone using Claude AI for predictions — no backend needed!

```bash
# Just open the file
open veritas-app.html
# or drag into Chrome/Firefox
```

**Login:** `admin@veritas.lk` / `password`

---

### Option B — Full Stack with Backend

#### Step 1: Install Python dependencies
```bash
pip install pandas scikit-learn joblib openpyxl
```

#### Step 2: Train the model
```bash
cd fakenews-backend
mkdir -p data models
cp /path/to/fake_new_dataset.xlsx data/
python3 scripts/train.py --data data/fake_new_dataset.xlsx --output models/
```

#### Step 3: Install Node.js dependencies
```bash
cd fakenews-backend
npm install
```

#### Step 4: Configure environment
```bash
cp .env.example .env
# Edit .env with your API keys (optional)
```

#### Step 5: Start backend
```bash
npm start
# API running at http://localhost:3001
```

#### Step 6: Open frontend
Open `veritas-app.html` in your browser. The app auto-connects to `localhost:3001`.

---

## 🔌 API Endpoints

### Authentication
```
POST /api/auth/login        # { email, password } → { token, user }
POST /api/auth/register     # { name, email, password } → { token, user }
GET  /api/auth/me           # (auth) → user object
```

### Analysis
```
POST /api/analyze           # { text, title?, source? } → prediction result
```

**Request:**
```json
{
  "title": "Coconut oil cures COVID-19",
  "text": "A viral WhatsApp message claims...",
  "source": "WhatsApp"
}
```

**Response:**
```json
{
  "id": "uuid",
  "prediction": "FAKE",
  "confidence": 94.2,
  "explanation": "This content shows classic misinformation patterns...",
  "indicators": {
    "linguistic": "Sensational language detected",
    "source": "Unverified social media",
    "consistency": "Contradicts WHO guidelines"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Reports
```
GET    /api/reports?page=1&limit=10&filter=FAKE
GET    /api/reports/:id
POST   /api/reports/save/:id
GET    /api/reports/saved/all
DELETE /api/reports/:id
```

### News
```
GET /api/news/live?q=COVID+Sri+Lanka
GET /api/news/trending-fake
GET /api/news/trusted-sources
GET /api/news/fact-check?query=text
```

### Stats & Admin
```
GET /api/stats
GET /api/admin/users
POST /api/admin/users
```

---

## 🌐 Optional API Integrations

### GNews API (Live News)
1. Sign up at https://gnews.io
2. Add to `.env`: `GNEWS_API_KEY=your_key`

### NewsAPI (Alternative)
1. Sign up at https://newsapi.org
2. Add to `.env`: `NEWSAPI_KEY=your_key`

### Google Fact Check API
1. Enable at https://console.cloud.google.com
2. Add to `.env`: `GOOGLE_FACTCHECK_KEY=your_key`

---

## 🧠 ML Pipeline Details

### Text Preprocessing
1. **Lowercase** all text
2. **Remove URLs** (`http://...`, `www...`)
3. **Remove HTML** tags
4. **Remove numbers**
5. **Remove punctuation**
6. **Remove stopwords** (custom English list)
7. **Filter short tokens** (< 3 chars)

### Feature Extraction
- **TF-IDF Vectorizer** with 10,000 features
- **N-gram range:** (1, 2) — unigrams and bigrams
- **Sublinear TF scaling** for better performance

### Models Trained
- Multinomial Naive Bayes
- Logistic Regression (L2, balanced)
- Linear SVM (balanced)
- Random Forest (100 trees, balanced)

### Prediction Labels
| Label | Description |
|-------|-------------|
| `FAKE` | Misinformation, conspiracy, unverified claims |
| `REAL` | Verified, credible, from trusted sources |
| `PARTIALLY TRUE` | Mixed accuracy, requires verification |

---

## 🔧 Retrain with New Data

```bash
# Add new CSV or Excel data
python3 scripts/train.py --data new_data.xlsx --output models/

# Test a prediction
python3 scripts/train.py --predict "Coconut oil cures COVID according to WhatsApp"
```

---

## 🗄️ Database Schema (Future MongoDB)

```javascript
// users collection
{
  _id: ObjectId,
  name: String,
  email: String (unique),
  password: String (bcrypt),
  role: "admin" | "analyst",
  createdAt: Date
}

// reports collection
{
  _id: ObjectId,
  userId: ObjectId,
  title: String,
  text: String,
  source: String,
  prediction: "FAKE" | "REAL" | "PARTIALLY TRUE",
  confidence: Number (0-100),
  explanation: String,
  saved: Boolean,
  timestamp: Date
}
```

---

## 🚀 Deployment

### Vercel (Frontend)
```bash
# Drop veritas-app.html into Vercel dashboard
# Or use vercel CLI:
vercel --prod
```

### Railway / Render (Backend)
```bash
# Set environment variables in dashboard
# Deploy from GitHub
git push origin main
```

### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY fakenews-backend/ .
RUN npm install
EXPOSE 3001
CMD ["node", "server.js"]
```

---

## 🔐 Security Features
- JWT authentication (24h expiry)
- bcrypt password hashing (10 rounds)
- Rate limiting (100 req/15min)
- Helmet.js security headers
- CORS configured
- Input validation

---

## 📞 Support & Contact
Built for Sri Lanka healthcare misinformation research.
Ministry of Health Sri Lanka: https://www.health.gov.lk
WHO Sri Lanka: https://www.who.int/srilanka
# AAsiq-sir-Project
# AAsiq-sir-Project
