const express = require('express');
const axios = require('axios');

const router = express.Router();

// Curated Sri Lanka COVID/health fake news examples for demo
const TRENDING_FAKE = [
  { id: '1', title: 'Coconut oil cures COVID-19, claims viral WhatsApp message', confidence: 94, category: 'Health Remedy', views: 12400, date: '2024-01-15' },
  { id: '2', title: '5G towers spreading coronavirus in Colombo', confidence: 97, category: 'Technology', views: 8900, date: '2024-01-12' },
  { id: '3', title: 'Ayurvedic drink guaranteed to prevent COVID infection', confidence: 88, category: 'Traditional Medicine', views: 15600, date: '2024-01-10' },
  { id: '4', title: 'COVID vaccine contains microchips tracking Sri Lankans', confidence: 99, category: 'Vaccine', views: 23100, date: '2024-01-08' },
  { id: '5', title: 'Drinking hot water every 15 minutes kills coronavirus', confidence: 91, category: 'Prevention', views: 7300, date: '2024-01-06' },
  { id: '6', title: 'Garlic consumption completely eliminates COVID risk', confidence: 86, category: 'Nutrition', views: 5800, date: '2024-01-04' },
];

const TRUSTED_SOURCES = [
  { name: 'Ministry of Health Sri Lanka', url: 'https://www.health.gov.lk', trustScore: 99, category: 'Government' },
  { name: 'WHO - Sri Lanka', url: 'https://www.who.int/srilanka', trustScore: 98, category: 'International' },
  { name: 'Epidemiology Unit', url: 'https://www.epid.gov.lk', trustScore: 97, category: 'Government' },
  { name: 'Daily Mirror Health', url: 'https://www.dailymirror.lk/health', trustScore: 82, category: 'Media' },
  { name: 'The Island - Health', url: 'https://island.lk/health', trustScore: 80, category: 'Media' },
  { name: 'Colombo Gazette', url: 'https://colombogazette.com', trustScore: 78, category: 'Media' },
];

router.get('/trending-fake', (req, res) => {
  res.json({ data: TRENDING_FAKE, total: TRENDING_FAKE.length });
});

router.get('/trusted-sources', (req, res) => {
  res.json({ data: TRUSTED_SOURCES });
});

router.get('/live', async (req, res) => {
  const { q = 'COVID Sri Lanka health', pageSize = 6 } = req.query;
  const GNEWS_KEY = process.env.GNEWS_API_KEY;
  const NEWSAPI_KEY = process.env.NEWSAPI_KEY;

  try {
    if (GNEWS_KEY) {
      const response = await axios.get(`https://gnews.io/api/v4/search`, {
        params: { q, lang: 'en', country: 'lk', max: pageSize, token: GNEWS_KEY },
        timeout: 8000
      });
      return res.json({ source: 'gnews', articles: response.data.articles || [] });
    } else if (NEWSAPI_KEY) {
      const response = await axios.get('https://newsapi.org/v2/everything', {
        params: { q: `${q} site:health.gov.lk OR site:who.int`, pageSize, language: 'en', apiKey: NEWSAPI_KEY },
        timeout: 8000
      });
      return res.json({ source: 'newsapi', articles: response.data.articles || [] });
    } else {
      // Demo articles when no API key
      return res.json({
        source: 'demo',
        articles: [
          { title: 'Sri Lanka reports new COVID variants under surveillance', description: 'Health authorities monitoring new variants circulating globally.', url: '#', publishedAt: new Date().toISOString(), source: { name: 'Ministry of Health' } },
          { title: 'Vaccination campaign reaches rural Sri Lanka', description: 'Mobile vaccination units deployed to remote areas.', url: '#', publishedAt: new Date(Date.now()-86400000).toISOString(), source: { name: 'Epidemiology Unit' } },
          { title: 'WHO updates COVID guidelines for South Asia', description: 'Updated protocols for healthcare workers and public settings.', url: '#', publishedAt: new Date(Date.now()-172800000).toISOString(), source: { name: 'WHO' } },
        ]
      });
    }
  } catch (err) {
    res.json({ source: 'error', articles: [], error: 'News fetch failed - API key may be required' });
  }
});

router.get('/fact-check', async (req, res) => {
  const { query } = req.query;
  if (!query) return res.status(400).json({ error: 'Query required' });
  
  const FC_KEY = process.env.GOOGLE_FACTCHECK_KEY;
  if (!FC_KEY) {
    return res.json({
      claims: [{
        text: query,
        claimant: 'Social Media',
        rating: 'No fact check available - configure GOOGLE_FACTCHECK_KEY',
        url: 'https://toolbox.google.com/factcheck/explorer'
      }]
    });
  }
  
  try {
    const response = await axios.get('https://factchecktools.googleapis.com/v1alpha1/claims:search', {
      params: { query, languageCode: 'en', key: FC_KEY },
      timeout: 8000
    });
    res.json({ claims: response.data.claims || [] });
  } catch {
    res.json({ claims: [] });
  }
});

module.exports = router;
