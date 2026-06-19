const express = require('express');
const bcrypt = require('bcryptjs');
const { v4: uuidv4 } = require('uuid');

module.exports = (db) => {
  const router = express.Router();

  router.get('/users', (req, res) => {
    const users = db.users.map(({ password, ...u }) => u);
    res.json({ data: users, total: users.length });
  });

  router.post('/users', async (req, res) => {
    const { name, email, password, role = 'analyst' } = req.body;
    if (!name || !email || !password) return res.status(400).json({ error: 'All fields required' });
    if (db.users.find(u => u.email === email)) return res.status(409).json({ error: 'Email already exists' });

    const hashed = await bcrypt.hash(password, 10);
    const user = { id: uuidv4(), name, email, password: hashed, role, createdAt: new Date().toISOString() };
    db.users.push(user);

    const { password: _, ...safe } = user;
    res.status(201).json(safe);
  });

  router.put('/users/:id', (req, res) => {
    const idx = db.users.findIndex(u => u.id === req.params.id);
    if (idx === -1) return res.status(404).json({ error: 'User not found' });
    db.users[idx] = { ...db.users[idx], ...req.body, id: req.params.id };
    const { password, ...safe } = db.users[idx];
    res.json(safe);
  });

  router.delete('/users/:id', (req, res) => {
    const index = db.users.findIndex(u => u.id === req.params.id);
    if (index === -1) return res.status(404).json({ error: 'User not found' });
    db.users.splice(index, 1);
    res.json({ success: true });
  });

  router.get('/stats', (req, res) => {
    res.json({
      totalUsers: db.users.length,
      totalReports: db.reports.length,
      savedReports: db.savedReports.length
    });
  });

  return router;
};
