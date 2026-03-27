import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiClock, FiChevronLeft, FiChevronRight, FiFilter, FiSearch } from 'react-icons/fi';
import { predictionService } from '../services/api';
import { API_BASE } from '../services/api';
import './History.css';

const DISEASE_INFO = {
  healthy: { icon: '🌿', color: '#16a34a', label: 'Healthy' },
  bacteria: { icon: '🦠', color: '#dc2626', label: 'Bacteria' },
  fungi: { icon: '🍄', color: '#9333ea', label: 'Fungi' },
  virus: { icon: '🧬', color: '#ea580c', label: 'Virus' },
  pests: { icon: '🐛', color: '#ca8a04', label: 'Pests' },
};

const SEVERITY_CONFIG = {
  none: { label: 'Healthy', color: '#16a34a', bg: 'rgba(22,163,74,0.1)' },
  low: { label: 'Low Risk', color: '#ca8a04', bg: 'rgba(202,138,4,0.1)' },
  medium: { label: 'Medium Risk', color: '#ea580c', bg: 'rgba(234,88,12,0.1)' },
  high: { label: 'High Risk', color: '#dc2626', bg: 'rgba(220,38,38,0.1)' },
};

function timeAgo(dateStr) {
  if (!dateStr) return 'Unknown date';
  const now = new Date();
  const date = new Date(dateStr);
  const diff = Math.floor((now - date) / 1000);
  if (diff < 60) return 'Just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function History() {
  const [predictions, setPredictions] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    loadHistory();
  }, [page]);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const res = await predictionService.getHistory(page, 20);
      setPredictions(res.data.predictions || []);
      setTotalPages(res.data.pages || 1);
      setTotal(res.data.total || 0);
    } catch (err) {
      setPredictions([]);
    } finally {
      setLoading(false);
    }
  };

  const filtered = predictions.filter((p) => {
    const cls = (p.predicted_class || '').toLowerCase();
    if (filter === 'healthy' && cls !== 'healthy') return false;
    if (filter === 'diseased' && cls === 'healthy') return false;
    if (searchQuery && !cls.includes(searchQuery.toLowerCase())) return false;
    return true;
  });

  const getInfo = (p) => {
    const cls = (p.predicted_class || 'unknown').toLowerCase();
    return DISEASE_INFO[cls] || { icon: '❓', color: '#64748b', label: p.predicted_class || 'Unknown' };
  };

  const getSeverity = (p) => {
    return SEVERITY_CONFIG[p.severity] || SEVERITY_CONFIG.none;
  };

  const healthyCount = predictions.filter((p) => (p.predicted_class || '').toLowerCase() === 'healthy').length;
  const diseasedCount = predictions.length - healthyCount;

  return (
    <div className="history-page fade-in">
      {/* Header */}
      <div className="history-header">
        <div>
          <h2>Scan History</h2>
          <p className="history-subtitle">{total} total scans performed</p>
        </div>
        <div className="history-summary-pills">
          <span className="history-pill pill-healthy">🌿 {healthyCount} Healthy</span>
          <span className="history-pill pill-diseased">⚠️ {diseasedCount} Issues</span>
        </div>
      </div>

      {/* Filters */}
      <div className="history-toolbar">
        <div className="history-search">
          <FiSearch className="history-search-icon" />
          <input
            type="text"
            placeholder="Search predictions..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="history-search-input"
          />
        </div>
        <div className="history-filters">
          <FiFilter className="history-filter-icon" />
          {['all', 'healthy', 'diseased'].map((f) => (
            <button
              key={f}
              className={`history-filter-btn ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
            >
              {f === 'all' ? 'All' : f === 'healthy' ? '🌿 Healthy' : '⚠️ Diseased'}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}>
          <div className="spinner" />
        </div>
      ) : filtered.length === 0 ? (
        <div className="history-empty card">
          <FiClock style={{ fontSize: '2.5rem', color: 'var(--color-text-muted)' }} />
          <h3>No scan history yet</h3>
          <p>Your prediction results will appear here after you scan a plant.</p>
          <Link to="/scan" className="btn btn-primary" style={{ marginTop: '1rem' }}>
            Start Scanning
          </Link>
        </div>
      ) : (
        <>
          <div className="history-grid">
            {filtered.map((p, i) => {
              const info = getInfo(p);
              const sev = getSeverity(p);
              const conf = p.confidence ? (p.confidence * 100).toFixed(0) : 0;
              const topPredictions = p.all_predictions
                ? Object.entries(p.all_predictions).sort(([, a], [, b]) => b - a).slice(0, 3)
                : [];

              return (
                <Link to={`/results/${p.id}`} className="history-card card" key={p.id || i}>
                  {/* Uploaded image thumbnail */}
                  {p.image_filename && (
                    <div className="history-card-image">
                      <img
                        src={`${API_BASE}/api/predict/images/${p.image_filename}`}
                        alt="Scanned plant"
                        loading="lazy"
                      />
                    </div>
                  )}

                  {/* Card header with icon and disease name */}
                  <div className="history-card-header">
                    <div className="history-card-icon" style={{ background: `${info.color}15`, color: info.color }}>
                      <span className="history-card-emoji">{info.icon}</span>
                    </div>
                    <div className="history-card-title">
                      <span className="history-card-name">{info.label}</span>
                      <span className="history-card-time">{timeAgo(p.created_at)}</span>
                    </div>
                    <div className="history-card-conf" style={{ color: info.color }}>
                      {conf}%
                    </div>
                  </div>

                  {/* Severity badge */}
                  <div className="history-card-severity" style={{ background: sev.bg, color: sev.color }}>
                    {sev.label}
                  </div>

                  {/* Mini probability bars */}
                  {topPredictions.length > 0 && (
                    <div className="history-card-probs">
                      {topPredictions.map(([cls, prob]) => {
                        const clsInfo = DISEASE_INFO[cls.toLowerCase()] || { color: '#64748b' };
                        return (
                          <div className="history-prob-row" key={cls}>
                            <span className="history-prob-label">{cls}</span>
                            <div className="history-prob-bar">
                              <div
                                className="history-prob-fill"
                                style={{ width: `${prob * 100}%`, background: clsInfo.color }}
                              />
                            </div>
                            <span className="history-prob-pct">{(prob * 100).toFixed(0)}%</span>
                          </div>
                        );
                      })}
                    </div>
                  )}

                  {/* Treatment preview */}
                  {p.treatment && p.treatment.length > 0 && (
                    <div className="history-card-treatment">
                      <span className="history-treatment-label">💊 Treatment:</span>
                      <span className="history-treatment-text">{p.treatment[0]}</span>
                    </div>
                  )}
                </Link>
              );
            })}
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="history-pagination">
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
              >
                <FiChevronLeft /> Previous
              </button>
              <span className="history-page-info">
                Page {page} of {totalPages}
              </span>
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
              >
                Next <FiChevronRight />
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default History;
