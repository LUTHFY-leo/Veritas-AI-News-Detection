require('dotenv').config();
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const { v4: uuidv4 } = require('uuid');
const path = require('path');

const app = express();

// Security middleware
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'", "'unsafe-inline'", "'unsafe-eval'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
      imgSrc: ["'self'", "data:", "https:"],
    },
  },
}));
app.use(cors({ origin: '*', methods: ['GET','POST','PUT','DELETE'], allowedHeaders: ['Content-Type','Authorization'] }));
app.use(express.json({ limit: '10mb' }));

// Serve static files
app.use(express.static(__dirname));

// Rate limiting
const limiter = rateLimit({ windowMs: 15 * 60 * 1000, max: 100, message: { error: 'Too many requests' } });
app.use('/api/', limiter);

// In-memory storage
const db = {
  users: [
    { id: '1', name: 'Admin User', email: 'admin@veritas.lk', password: '$2a$10$iGa8UCh3mDKpBPT5tfxHMu/xVgZPoJY6w/iZfvlECxw.bEOGWSG5G', role: 'admin', createdAt: new Date().toISOString() },
    { id: '2', name: 'Mjm Jahir', email: 'jahir@veritas.lk', password: '$2a$10$iGa8UCh3mDKpBPT5tfxHMu/xVgZPoJY6w/iZfvlECxw.bEOGWSG5G', role: 'admin', createdAt: new Date().toISOString() },
    { id: '3', name: 'Analyst', email: 'analyst@veritas.lk', password: '$2a$10$iGa8UCh3mDKpBPT5tfxHMu/xVgZPoJY6w/iZfvlECxw.bEOGWSG5G', role: 'analyst', createdAt: new Date().toISOString() }
  ],
  reports: [],
  savedReports: []
};

// Routes
app.use('/api/auth', require('./routes/auth')(db));
app.use('/api/analyze', require('./routes/analyze')(db));
app.use('/api/news', require('./routes/news'));
app.use('/api/reports', require('./routes/reports')(db));
app.use('/api/admin', require('./routes/admin')(db));
app.use('/api/stats', require('./routes/stats')(db));

app.get('/api/health', (req, res) => res.json({ status: 'ok', version: '1.0.0', timestamp: new Date().toISOString() }));

// Root route - serve the HTML file
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'veritas-app.html'));
});

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => console.log(`🚀 Veritas API running on port ${PORT}`));

module.exports = app;
