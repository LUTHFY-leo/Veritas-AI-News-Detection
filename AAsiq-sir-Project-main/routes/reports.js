const express = require('express');

module.exports = (db) => {
  const router = express.Router();

  router.get('/', (req, res) => {
    const { page = 1, limit = 10, filter } = req.query;
    let reports = [...db.reports];
    if (filter && filter !== 'all') reports = reports.filter(r => r.prediction === filter.toUpperCase());
    const start = (page - 1) * limit;
    res.json({ data: reports.slice(start, start + parseInt(limit)), total: reports.length, page: parseInt(page) });
  });

  router.get('/saved/all', (req, res) => {
    res.json({ data: db.savedReports, total: db.savedReports.length });
  });

  router.get('/:id', (req, res) => {
    const report = db.reports.find(r => r.id === req.params.id);
    if (!report) return res.status(404).json({ error: 'Report not found' });
    res.json(report);
  });

  router.post('/save/:id', (req, res) => {
    const report = db.reports.find(r => r.id === req.params.id);
    if (!report) return res.status(404).json({ error: 'Report not found' });
    if (!db.savedReports.find(r => r.id === report.id)) db.savedReports.push(report);
    res.json({ success: true, message: 'Report saved' });
  });

  router.delete('/:id', (req, res) => {
    const index = db.reports.findIndex(r => r.id === req.params.id);
    if (index === -1) return res.status(404).json({ error: 'Report not found' });
    db.reports.splice(index, 1);
    res.json({ success: true });
  });

  return router;
};
