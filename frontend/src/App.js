import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import axios from 'axios';

// API configuration
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Navigation component
const Navbar = ({ user, onLogout }) => (
  <nav className="navbar container">
    <div className="logo">⚡ GPU Pool</div>
    <div className="nav-links">
      {user ? (
        <>
          <Link to="/dashboard" className="nav-link">Дашборд</Link>
          <Link to="/gpu-servers" className="nav-link">Мои GPU</Link>
          <button onClick={onLogout} className="btn btn-secondary">Выйти</button>
        </>
      ) : (
        <>
          <Link to="/login" className="nav-link">Вход</Link>
          <Link to="/register" className="btn btn-primary">Регистрация</Link>
        </>
      )}
    </div>
  </nav>
);

// Home page
const Home = () => (
  <div className="hero">
    <div className="badge">🔥 Уже 340+ GPU в пуле</div>
    <h1>Пассивный доход<br />на <span style={{ color: '#00ff88' }}>видеокартах</span></h1>
    <p className="hero-subtitle">
      Подключите GPU к международным пулам и зарабатывайте от 30 ₽/час на каждой карте
    </p>
    <div className="hero-buttons">
      <Link to="/register" className="btn btn-primary btn-large">
        🚀 Начать зарабатывать
      </Link>
      <Link to="/calculator" className="btn btn-secondary btn-large">
        📊 Рассчитать доход
      </Link>
    </div>
    
    <div className="stats-grid container">
      <div className="card stat-card">
        <div className="stat-value">340+</div>
        <div className="stat-label">GPU в пуле</div>
      </div>
      <div className="card stat-card">
        <div className="stat-value">85+</div>
        <div className="stat-label">Владельцев</div>
      </div>
      <div className="card stat-card">
        <div className="stat-value">99.7%</div>
        <div className="stat-label">Uptime</div>
      </div>
    </div>
  </div>
);

// Login page
const Login = ({ onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    try {
      const response = await api.post('/auth/login', { email, password });
      const { access_token } = response.data;
      localStorage.setItem('token', access_token);
      onLogin();
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка входа');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ maxWidth: '400px', padding: '60px 20px' }}>
      <div className="card">
        <h2 style={{ marginBottom: '30px', textAlign: 'center' }}>Вход</h2>
        {error && <div className="alert alert-error">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Email</label>
            <input
              type="email"
              className="form-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Пароль</label>
            <input
              type="password"
              className="form-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>
          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: '100%' }}
            disabled={loading}
          >
            {loading ? 'Вход...' : 'Войти'}
          </button>
        </form>
        <p style={{ textAlign: 'center', marginTop: '20px', fontSize: '14px', color: 'rgba(255,255,255,0.5)' }}>
          Нет аккаунта? <Link to="/register" style={{ color: '#00ff88' }}>Зарегистрироваться</Link>
        </p>
      </div>
    </div>
  );
};

// Register page
const Register = ({ onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    try {
      await api.post('/auth/register', { email, password, full_name: fullName });
      // Auto login after register
      const loginResponse = await api.post('/auth/login', { email, password });
      const { access_token } = loginResponse.data;
      localStorage.setItem('token', access_token);
      onLogin();
    } catch (err) {
      setError(err.response?.data?.detail || 'Ошибка регистрации');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ maxWidth: '400px', padding: '60px 20px' }}>
      <div className="card">
        <h2 style={{ marginBottom: '30px', textAlign: 'center' }}>Регистрация</h2>
        {error && <div className="alert alert-error">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Имя</label>
            <input
              type="text"
              className="form-input"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Иван Иванов"
            />
          </div>
          <div className="form-group">
            <label className="form-label">Email</label>
            <input
              type="email"
              className="form-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </div>
          <div className="form-group">
            <label className="form-label">Пароль</label>
            <input
              type="password"
              className="form-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Минимум 8 символов"
              required
            />
          </div>
          <button
            type="submit"
            className="btn btn-primary"
            style={{ width: '100%' }}
            disabled={loading}
          >
            {loading ? 'Создание...' : 'Создать аккаунт'}
          </button>
        </form>
        <p style={{ textAlign: 'center', marginTop: '20px', fontSize: '14px', color: 'rgba(255,255,255,0.5)' }}>
          Уже есть аккаунт? <Link to="/login" style={{ color: '#00ff88' }}>Войти</Link>
        </p>
      </div>
    </div>
  );
};

// Dashboard (protected)
const Dashboard = ({ user }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await api.get('/users/me/stats');
        setStats(response.data);
      } catch (err) {
        console.error('Failed to load stats:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) return <div className="container" style={{ padding: '60px 20px' }}>Загрузка...</div>;

  return (
    <div className="container" style={{ padding: '40px 20px' }}>
      <h2 style={{ marginBottom: '30px' }}>Добро пожаловать, {user?.email}</h2>
      
      <div className="stats-grid">
        <div className="card stat-card">
          <div className="stat-value" style={{ color: '#fff' }}>
            {stats?.balance?.toLocaleString() || 0} ₽
          </div>
          <div className="stat-label">Баланс</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value" style={{ color: '#00ff88' }}>
            {stats?.total_earnings?.toLocaleString() || 0} ₽
          </div>
          <div className="stat-label">Заработано всего</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value">{stats?.gpu_servers_count || 0}</div>
          <div className="stat-label">Всего GPU</div>
        </div>
        <div className="card stat-card">
          <div className="stat-value" style={{ color: '#00ff88' }}>
            {stats?.active_servers || 0}
          </div>
          <div className="stat-label">Активных</div>
        </div>
      </div>

      <div className="card" style={{ marginTop: '30px' }}>
        <h3 style={{ marginBottom: '20px' }}>Быстрые действия</h3>
        <div style={{ display: 'flex', gap: '16px', flexWrap: 'wrap' }}>
          <Link to="/gpu-servers/new" className="btn btn-primary">
            ➕ Добавить GPU
          </Link>
          <Link to="/withdraw" className="btn btn-secondary">
            💰 Вывести средства
          </Link>
        </div>
      </div>
    </div>
  );
};

// GPU Servers list
const GPUServers = () => {
  const [servers, setServers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchServers = async () => {
      try {
        const response = await api.get('/gpu-servers');
        setServers(response.data);
      } catch (err) {
        console.error('Failed to load servers:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchServers();
  }, []);

  if (loading) return <div className="container" style={{ padding: '60px 20px' }}>Загрузка...</div>;

  return (
    <div className="container" style={{ padding: '40px 20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
        <h2>Мои GPU серверы</h2>
        <Link to="/gpu-servers/new" className="btn btn-primary">
          ➕ Добавить
        </Link>
      </div>

      {servers.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '60px 20px' }}>
          <p style={{ color: 'rgba(255,255,255,0.5)', marginBottom: '20px' }}>
            У вас пока нет добавленных GPU
          </p>
          <Link to="/gpu-servers/new" className="btn btn-primary">
            Добавить первый GPU
          </Link>
        </div>
      ) : (
        <div style={{ display: 'grid', gap: '20px' }}>
          {servers.map((server) => (
            <div key={server.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <h3 style={{ marginBottom: '8px' }}>{server.name}</h3>
                  <p style={{ color: 'rgba(255,255,255,0.5)', fontSize: '14px' }}>
                    {server.gpu_model} × {server.gpu_count} • {server.price_per_hour} ₽/час
                  </p>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <span
                    style={{
                      display: 'inline-block',
                      padding: '4px 12px',
                      borderRadius: '20px',
                      fontSize: '12px',
                      background: server.status === 'online' ? 'rgba(0,255,136,0.1)' : 'rgba(255,68,68,0.1)',
                      color: server.status === 'online' ? '#00ff88' : '#ff4444',
                    }}
                  >
                    {server.status === 'online' ? '● Онлайн' : '● Офлайн'}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

// Calculator
const Calculator = () => (
  <div className="container" style={{ padding: '60px 20px' }}>
    <h2 style={{ textAlign: 'center', marginBottom: '40px' }}>⚡ Калькулятор доходности</h2>
    <div className="card" style={{ maxWidth: '800px', margin: '0 auto' }}>
      <p style={{ textAlign: 'center', color: 'rgba(255,255,255,0.5)' }}>
        Калькулятор в разработке...
      </p>
    </div>
  </div>
);

// Main App
const App = () => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in
    const token = localStorage.getItem('token');
    if (token) {
      // Fetch user data
      api.get('/users/me')
        .then((response) => {
          setUser(response.data);
        })
        .catch(() => {
          localStorage.removeItem('token');
        })
        .finally(() => {
          setLoading(false);
        });
    } else {
      setLoading(false);
    }
  }, []);

  const handleLogin = () => {
    api.get('/users/me').then((response) => {
      setUser(response.data);
    });
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  if (loading) return <div style={{ padding: '40px', textAlign: 'center' }}>Загрузка...</div>;

  return (
    <Router>
      <div>
        <Navbar user={user} onLogout={handleLogout} />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <Login onLogin={handleLogin} />} />
          <Route path="/register" element={user ? <Navigate to="/dashboard" /> : <Register onLogin={handleLogin} />} />
          <Route path="/dashboard" element={user ? <Dashboard user={user} /> : <Navigate to="/login" />} />
          <Route path="/gpu-servers" element={user ? <GPUServers /> : <Navigate to="/login" />} />
          <Route path="/calculator" element={<Calculator />} />
        </Routes>
      </div>
    </Router>
  );
};

export default App;
