import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiCamera, FiActivity, FiDroplet, FiClock, FiArrowRight, FiShield, FiAlertTriangle, FiHeart, FiTrendingUp, FiCloud, FiThermometer, FiWind } from 'react-icons/fi';
import { useAuth } from '../context/AuthContext';
import { predictionService } from '../services/api';
import './Dashboard.css';

const DISEASE_INFO = {
  healthy: { icon: '🌿', color: '#16a34a', label: 'Healthy' },
  bacteria: { icon: '🦠', color: '#dc2626', label: 'Bacteria' },
  fungi: { icon: '🍄', color: '#9333ea', label: 'Fungi' },
  virus: { icon: '🧬', color: '#ea580c', label: 'Virus' },
  pests: { icon: '🐛', color: '#ca8a04', label: 'Pests' },
};

const WEATHER_DISEASE_RISKS = [
  { condition: 'High Humidity (>80%)', risk: 'Fungal infections spread rapidly — increase air circulation', icon: '🍄', level: 'high', check: (w) => w.humidity > 80 },
  { condition: 'Warm & Humid (>25°C, >70%)', risk: 'Bacterial diseases thrive — avoid overhead watering', icon: '🦠', level: 'medium', check: (w) => w.temp > 25 && w.humidity > 70 },
  { condition: 'Warm Temperatures (>28°C)', risk: 'Pest activity increases — inspect plants frequently', icon: '🐛', level: 'medium', check: (w) => w.temp > 28 },
  { condition: 'Cool & Wet (<15°C, >75%)', risk: 'Powdery mildew risk — ensure good drainage', icon: '🍄', level: 'medium', check: (w) => w.temp < 15 && w.humidity > 75 },
  { condition: 'Strong Wind (>30 km/h)', risk: 'Virus-carrying insects spread quickly — use barriers', icon: '🧬', level: 'low', check: (w) => w.wind > 30 },
];

function timeAgo(dateStr) {
  if (!dateStr) return '';
  const now = new Date();
  const date = new Date(dateStr);
  const diff = Math.floor((now - date) / 1000);
  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

function Dashboard() {
  const { user } = useAuth();
  const [recentScans, setRecentScans] = useState([]);
  const [stats, setStats] = useState({ total: 0, healthy: 0, diseased: 0 });
  const [distribution, setDistribution] = useState({});
  const [severityDist, setSeverityDist] = useState({});
  const [healthScore, setHealthScore] = useState(100);
  const [avgConfidence, setAvgConfidence] = useState(0);
  const [loading, setLoading] = useState(true);
  const [weather, setWeather] = useState(null);
  const [weatherLoading, setWeatherLoading] = useState(true);
  const [weatherError, setWeatherError] = useState('');
  const [activeAlerts, setActiveAlerts] = useState([]);

  useEffect(() => {
    loadDashboard();
    loadWeather();
  }, []);

  const loadWeather = async () => {
    try {
      const pos = await new Promise((resolve, reject) => {
        if (!navigator.geolocation) return reject(new Error('Geolocation not supported'));
        navigator.geolocation.getCurrentPosition(resolve, reject, { timeout: 10000 });
      });
      const { latitude, longitude } = pos.coords;
      const res = await fetch(
        `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code`
      );
      const data = await res.json();
      if (data.current) {
        const w = {
          temp: data.current.temperature_2m,
          humidity: data.current.relative_humidity_2m,
          wind: data.current.wind_speed_10m,
          code: data.current.weather_code,
        };
        setWeather(w);
        const alerts = WEATHER_DISEASE_RISKS.filter(r => r.check(w));
        setActiveAlerts(alerts);
      }
    } catch {
      setWeatherError('Enable location to see weather-based disease alerts');
    } finally {
      setWeatherLoading(false);
    }
  };

  const loadDashboard = async () => {
    try {
      const res = await predictionService.getHistory(1, 50);
      const history = res.data.predictions || [];
      setRecentScans(history.slice(0, 5));

      const healthyCount = history.filter((p) => p.predicted_class?.toLowerCase() === 'healthy').length;
      const diseasedCount = history.filter((p) => p.predicted_class?.toLowerCase() !== 'healthy').length;
      setStats({
        total: res.data.total || history.length,
        healthy: healthyCount,
        diseased: diseasedCount,
      });

      // Disease distribution
      const dist = {};
      history.forEach((p) => {
        const cls = (p.predicted_class || 'Unknown').toLowerCase();
        dist[cls] = (dist[cls] || 0) + 1;
      });
      setDistribution(dist);

      // Severity distribution
      const sevDist = { none: 0, low: 0, medium: 0, high: 0 };
      history.forEach((p) => {
        const sev = (p.severity || 'none').toLowerCase();
        if (sevDist[sev] !== undefined) sevDist[sev]++;
      });
      setSeverityDist(sevDist);

      // Average confidence
      const totalConf = history.reduce((sum, p) => sum + (p.confidence || 0), 0);
      setAvgConfidence(history.length > 0 ? Math.round((totalConf / history.length) * 100) : 0);

      // Health score
      const score = history.length > 0 ? Math.round((healthyCount / history.length) * 100) : 100;
      setHealthScore(score);
    } catch (err) {
      // API may not be running yet
    } finally {
      setLoading(false);
    }
  };

  const getInfo = (cls) => {
    const key = (cls || 'unknown').toLowerCase();
    return DISEASE_INFO[key] || { icon: '❓', color: '#64748b', label: cls || 'Unknown' };
  };

  const statCards = [
    { icon: <FiActivity />, label: 'Total Scans', value: stats.total, color: '#16a34a' },
    { icon: <FiAlertTriangle />, label: 'Issues Found', value: stats.diseased, color: '#dc2626' },
    { icon: <FiShield />, label: 'Healthy Plants', value: stats.healthy, color: '#0891b2' },
    { icon: <FiTrendingUp />, label: 'Avg Confidence', value: `${avgConfidence}%`, color: '#7c3aed' },
  ];

  const TIPS = [
    { icon: '💧', title: 'Water Wisely', text: 'Overwatering is the #1 cause of houseplant death. Let soil dry between waterings.' },
    { icon: '☀️', title: 'Right Light', text: 'Most plants need 6+ hours of indirect sunlight. Watch for leaf burn or stretching.' },
    { icon: '🔍', title: 'Early Detection', text: 'Check leaves weekly for spots, discoloration, or pests. Early treatment means faster recovery.' },
    { icon: '✂️', title: 'Prune Regularly', text: 'Remove dead or yellowing leaves to help your plant focus energy on healthy growth.' },
  ];

  return (
    <div className="dashboard fade-in">
      {/* Welcome */}
      <div className="dash-welcome">
        <div>
          <h2 className="dash-greeting">
            Hello, {user?.username || 'Researcher'} 👋
          </h2>
          <p className="dash-subtitle">What would you like to analyze today?</p>
        </div>
        <Link to="/scan" className="btn btn-primary btn-lg">
          <FiCamera /> New Scan
        </Link>
      </div>

      {/* Stats */}
      <div className="dash-stats">
        {statCards.map((s, i) => (
          <div className="dash-stat card" key={i}>
            <div className="dash-stat-icon" style={{ background: `${s.color}15`, color: s.color }}>
              {s.icon}
            </div>
            <div>
              <div className="dash-stat-value">{loading ? '—' : s.value}</div>
              <div className="dash-stat-label">{s.label}</div>
            </div>
          </div>
        ))}

        {/* Health Score Card */}
        <div className="dash-stat dash-health-score card">
          <div className="dash-stat-icon" style={{
            background: healthScore >= 70 ? 'rgba(22,163,74,0.15)' : healthScore >= 40 ? 'rgba(245,158,11,0.15)' : 'rgba(220,38,38,0.15)',
            color: healthScore >= 70 ? '#16a34a' : healthScore >= 40 ? '#f59e0b' : '#dc2626',
          }}>
            <FiHeart />
          </div>
          <div>
            <div className="dash-stat-value" style={{
              color: healthScore >= 70 ? '#16a34a' : healthScore >= 40 ? '#f59e0b' : '#dc2626',
            }}>
              {loading ? '—' : `${healthScore}%`}
            </div>
            <div className="dash-stat-label">Health Score</div>
          </div>
        </div>
      </div>

      {/* Weather-Based Disease Alerts */}
      <div className="dash-weather card">
        <h3 className="dash-section-title"><FiCloud style={{ marginRight: '0.5rem' }} /> Weather-Based Disease Alerts</h3>
        {weatherLoading ? (
          <div className="dash-weather-loading">
            <div className="spinner" style={{ margin: '0 auto', width: '1.5rem', height: '1.5rem' }} />
            <p>Fetching weather data...</p>
          </div>
        ) : weatherError ? (
          <div className="dash-weather-error">
            <p>{weatherError}</p>
          </div>
        ) : weather ? (
          <>
            <div className="dash-weather-current">
              <div className="dash-weather-item">
                <FiThermometer />
                <span>{weather.temp}°C</span>
              </div>
              <div className="dash-weather-item">
                <FiDroplet />
                <span>{weather.humidity}%</span>
              </div>
              <div className="dash-weather-item">
                <FiWind />
                <span>{weather.wind} km/h</span>
              </div>
            </div>
            {activeAlerts.length > 0 ? (
              <div className="dash-weather-alerts">
                {activeAlerts.map((alert, i) => (
                  <div className={`dash-weather-alert alert-${alert.level}`} key={i}>
                    <span className="dash-alert-icon">{alert.icon}</span>
                    <div>
                      <strong>{alert.condition}</strong>
                      <p>{alert.risk}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="dash-weather-safe">
                <span>🌿</span> Current weather conditions are favorable for plant health!
              </div>
            )}
          </>
        ) : null}
      </div>

      {/* Severity Estimation */}
      <div className="dash-severity card">
        <h3 className="dash-section-title">Disease Severity Breakdown</h3>
        {loading || stats.total === 0 ? (
          <div className="dash-severity-empty">
            <p>Scan plants to see severity distribution.</p>
          </div>
        ) : (
          <div className="dash-severity-content">
            <div className="dash-severity-bars">
              {[
                { key: 'none', label: 'Healthy', color: '#16a34a' },
                { key: 'low', label: 'Low Risk', color: '#f59e0b' },
                { key: 'medium', label: 'Medium Risk', color: '#ea580c' },
                { key: 'high', label: 'High Risk', color: '#dc2626' },
              ].map(({ key, label, color }) => {
                const count = severityDist[key] || 0;
                const pct = stats.total > 0 ? Math.round((count / stats.total) * 100) : 0;
                return (
                  <div className="dash-severity-row" key={key}>
                    <div className="dash-severity-label">
                      <span className="dash-severity-dot" style={{ background: color }}></span>
                      {label}
                    </div>
                    <div className="dash-severity-bar-wrap">
                      <div className="dash-severity-bar" style={{ width: `${pct}%`, background: color }}></div>
                    </div>
                    <span className="dash-severity-pct">{count} ({pct}%)</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Disease Distribution + Quick Actions Side by Side */}
      <div className="dash-middle-grid">
        {/* Distribution */}
        <div className="dash-distribution card">
          <h3 className="dash-section-title">Disease Distribution</h3>
          {loading || Object.keys(distribution).length === 0 ? (
            <div className="dash-dist-empty">
              <p>No scan data yet. Upload plant images to see your distribution.</p>
            </div>
          ) : (
            <div className="dash-dist-list">
              {Object.entries(distribution)
                .sort(([, a], [, b]) => b - a)
                .map(([cls, count]) => {
                  const info = getInfo(cls);
                  const pct = stats.total > 0 ? Math.round((count / stats.total) * 100) : 0;
                  return (
                    <div className="dash-dist-row" key={cls}>
                      <span className="dash-dist-icon">{info.icon}</span>
                      <span className="dash-dist-label">{info.label}</span>
                      <div className="dash-dist-bar">
                        <div
                          className="dash-dist-fill"
                          style={{ width: `${pct}%`, background: info.color }}
                        />
                      </div>
                      <span className="dash-dist-count">{count}</span>
                      <span className="dash-dist-pct">{pct}%</span>
                    </div>
                  );
                })}
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="dash-actions card">
          <h3 className="dash-section-title">Quick Actions</h3>
          <div className="dash-action-list">
            <Link to="/scan" className="dash-action">
              <div className="dash-action-icon-wrap" style={{ background: 'rgba(22,163,74,0.1)', color: '#16a34a' }}>
                <FiCamera />
              </div>
              <div className="dash-action-text">
                <span className="dash-action-name">Scan Plant Disease</span>
                <span className="dash-action-desc">Upload a plant image for analysis</span>
              </div>
              <FiArrowRight className="dash-action-arrow" />
            </Link>
            <Link to="/compounds" className="dash-action">
              <div className="dash-action-icon-wrap" style={{ background: 'rgba(147,51,234,0.1)', color: '#9333ea' }}>
                <FiDroplet />
              </div>
              <div className="dash-action-text">
                <span className="dash-action-name">Explore Compounds</span>
                <span className="dash-action-desc">Classify natural drug compounds</span>
              </div>
              <FiArrowRight className="dash-action-arrow" />
            </Link>
            <Link to="/history" className="dash-action">
              <div className="dash-action-icon-wrap" style={{ background: 'rgba(8,145,178,0.1)', color: '#0891b2' }}>
                <FiClock />
              </div>
              <div className="dash-action-text">
                <span className="dash-action-name">View Past Results</span>
                <span className="dash-action-desc">Browse your scan history & trends</span>
              </div>
              <FiArrowRight className="dash-action-arrow" />
            </Link>
          </div>
        </div>
      </div>

      {/* Recent Scans */}
      <div className="dash-recent">
        <div className="dash-section-header">
          <h3 className="dash-section-title">Recent Scans</h3>
          <Link to="/history" className="dash-view-all">View all <FiArrowRight /></Link>
        </div>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '2rem' }}><div className="spinner" style={{ margin: '0 auto' }} /></div>
        ) : recentScans.length === 0 ? (
          <div className="dash-empty card">
            <p>No scans yet. Upload your first plant image to get started!</p>
            <Link to="/scan" className="btn btn-primary" style={{ marginTop: '1rem' }}>
              <FiCamera /> Start Scanning
            </Link>
          </div>
        ) : (
          <div className="dash-scan-list">
            {recentScans.map((scan, i) => {
              const info = getInfo(scan.predicted_class);
              const conf = scan.confidence ? (scan.confidence * 100).toFixed(0) : 0;
              return (
                <Link to={`/results/${scan.id}`} className="dash-scan-item card" key={i}>
                  <div className="dash-scan-icon" style={{ background: `${info.color}15`, color: info.color }}>
                    {info.icon}
                  </div>
                  <div className="dash-scan-info">
                    <span className="dash-scan-name">{info.label}</span>
                    <span className="dash-scan-date">{timeAgo(scan.created_at)}</span>
                  </div>
                  <div className="dash-scan-right">
                    <span className="dash-scan-conf" style={{ color: info.color }}>{conf}%</span>
                    {scan.severity && scan.severity !== 'none' && (
                      <span className={`dash-scan-severity sev-${scan.severity}`}>
                        {scan.severity}
                      </span>
                    )}
                  </div>
                </Link>
              );
            })}
          </div>
        )}
      </div>

      {/* Plant Care Tips */}
      <div className="dash-tips">
        <h3 className="dash-section-title">🌱 Plant Care Tips</h3>
        <div className="dash-tips-grid">
          {TIPS.map((tip, i) => (
            <div className="dash-tip card" key={i}>
              <span className="dash-tip-icon">{tip.icon}</span>
              <div>
                <span className="dash-tip-title">{tip.title}</span>
                <span className="dash-tip-text">{tip.text}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
