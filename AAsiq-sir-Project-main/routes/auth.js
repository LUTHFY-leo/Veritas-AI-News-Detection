const express = require('express');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { v4: uuidv4 } = require('uuid');

const JWT_SECRET = process.env.JWT_SECRET || 'veritas_secret_2024_srilanka';

module.exports = (db) => {
  const router = express.Router();

  router.post('/login', async (req, res) => {
    try {
      const { email, password } = req.body;
      if (!email || !password) return res.status(400).json({ error: 'Email and password required' });

      const user = db.users.find(u => u.email === email);
      if (!user) return res.status(401).json({ error: 'Invalid credentials' });

      const isMatch = await bcrypt.compare(password, user.password);
      if (!isMatch) return res.status(401).json({ error: 'Invalid credentials' });

      const token = jwt.sign(
        { id: user.id, email: user.email, role: user.role },
        JWT_SECRET,
        { expiresIn: '24h' }
      );

      const { password: _, ...userSafe } = user;
      res.json({ token, user: userSafe });
    } catch (err) {
      res.status(500).json({ error: 'Login failed', details: err.message });
    }
  });

  router.post('/register', async (req, res) => {
    try {
      const { name, email, password, role = 'analyst' } = req.body;
      if (!name || !email || !password) return res.status(400).json({ error: 'All fields required' });
      if (db.users.find(u => u.email === email)) return res.status(409).json({ error: 'Email already exists' });

      const hashed = await bcrypt.hash(password, 10);
      const user = { id: uuidv4(), name, email, password: hashed, role, createdAt: new Date().toISOString() };
      db.users.push(user);

      const token = jwt.sign({ id: user.id, email, role }, JWT_SECRET, { expiresIn: '24h' });
      const { password: _, ...userSafe } = user;
      res.status(201).json({ token, user: userSafe });
    } catch (err) {
      res.status(500).json({ error: 'Registration failed', details: err.message });
    }
  });

  router.get('/me', (req, res) => {
    const token = req.headers.authorization?.split(' ')[1];
    if (!token) return res.status(401).json({ error: 'No token' });
    try {
      const decoded = jwt.verify(token, JWT_SECRET);
      const user = db.users.find(u => u.id === decoded.id);
      if (!user) return res.status(404).json({ error: 'User not found' });
      const { password: _, ...userSafe } = user;
      res.json(userSafe);
    } catch {
      res.status(401).json({ error: 'Invalid token' });
    }
  });

  return router;
};
