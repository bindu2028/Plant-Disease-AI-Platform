import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { FiArrowLeft } from 'react-icons/fi';
import { predictionService } from '../services/api';
import './Results.css';

const DISEASE_INFO = {
  healthy: {
    icon: '🌿', color: '#16a34a', label: 'Healthy',
    description: 'Your plant appears healthy! No signs of disease, pests, or nutritional deficiency detected.',
    tips: ['Continue regular watering schedule', 'Ensure adequate sunlight', 'Monitor for any changes in leaf color'],
  },
  bacteria: {
    icon: '🦠', color: '#dc2626', label: 'Bacterial Infection',
    description: 'Bacterial diseases cause water-soaked spots, wilting, and soft rot. They spread rapidly in warm, humid conditions.',
    tips: ['Remove and destroy infected leaves', 'Avoid overhead watering', 'Apply copper-based bactericide', 'Improve air circulation'],
  },
  fungi: {
    icon: '🍄', color: '#9333ea', label: 'Fungal Infection',
    description: 'Fungal infections appear as spots, mold, mildew, or rust on leaves. They thrive in damp, poorly ventilated environments.',
    tips: ['Apply fungicide treatment', 'Remove affected foliage', 'Improve drainage and air flow', 'Avoid wetting leaves when watering'],
  },
  virus: {
    icon: '🧬', color: '#ea580c', label: 'Viral Infection',
    description: 'Plant viruses cause mosaic patterns, yellowing, stunted growth, and leaf curling. They are spread by insects and contaminated tools.',
    tips: ['Remove infected plants immediately', 'Control insect vectors (aphids, whiteflies)', 'Disinfect gardening tools', 'Use virus-resistant varieties'],
  },
  pests: {
    icon: '🐛', color: '#ca8a04', label: 'Pest Damage',
    description: 'Pest damage includes chewed leaves, holes, discoloration, and webbing. Common pests include aphids, spider mites, and caterpillars.',
    tips: ['Apply insecticidal soap or neem oil', 'Introduce beneficial insects (ladybugs)', 'Inspect plants regularly', 'Use physical barriers when possible'],
  },
};

const SEVERITY_CONFIG = {
  none: { label: 'No Issue', color: '#16a34a', bg: 'rgba(22,163,74,0.1)' },
  low: { label: 'Low Severity', color: '#ca8a04', bg: 'rgba(202,138,4,0.1)' },
  medium: { label: 'Medium Severity', color: '#ea580c', bg: 'rgba(234,88,12,0.1)' },
  high: { label: 'High Severity', color: '#dc2626', bg: 'rgba(220,38,38,0.1)' },
};

function Results() {
  const { id } = useParams();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadResult();
  }, [id]);

  const loadResult = async () => {
    try {
      const res = await predictionService.getResult(id);
      setResult(res.data.prediction || res.data);
    } catch (err) {
      // handle error
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: '4rem' }}>
        <div className="spinner" />
      </div>
    );
  }

  if (!result) {
    return (
      <div className="results-page fade-in">
        <div className="results-empty card">
          <h2>Result not found</h2>
          <p>The prediction result you're looking for doesn't exist.</p>
          <Link to="/dashboard" className="btn btn-primary" style={{ marginTop: '1rem' }}>
            <FiArrowLeft /> Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const cls = (result.predicted_class || 'unknown').toLowerCase();
  const info = DISEASE_INFO[cls] || { icon: '❓', color: '#64748b', label: result.predicted_class || 'Unknown', description: '', tips: [] };
  const sev = SEVERITY_CONFIG[result.severity] || SEVERITY_CONFIG.none;
  const confidence = result.confidence ? (result.confidence * 100).toFixed(1) : 0;

  return (
    <div className="results-page fade-in">
      <Link to="/history" className="results-back">
        <FiArrowLeft /> Back to History
      </Link>

      {/* Hero Banner */}
      <div className="results-hero card" style={{ borderLeft: `4px solid ${info.color}` }}>
        <div className="results-hero-left">
          <span className="results-hero-icon">{info.icon}</span>
          <div>
            <h2 className="results-hero-title">{info.label}</h2>
            <span className="results-hero-severity" style={{ background: sev.bg, color: sev.color }}>
              {sev.label}
            </span>
          </div>
        </div>
        <div className="results-hero-conf">
          <div className="results-conf-circle" style={{ '--conf-color': info.color, '--conf-pct': `${confidence}%` }}>
            <span className="results-conf-number">{confidence}%</span>
            <span className="results-conf-label">Confidence</span>
          </div>
        </div>
      </div>

      <div className="results-grid">
        {/* Left Column: Analysis */}
        <div className="results-analysis">
          {/* Description */}
          <div className="results-info-card card">
            <h3 className="results-section-title">📋 About This Condition</h3>
            <p className="results-description">{info.description}</p>
          </div>

          {/* All Predictions Chart */}
          {result.all_predictions && Object.keys(result.all_predictions).length > 0 && (
            <div className="results-predictions card">
              <h3 className="results-section-title">📊 Detection Breakdown</h3>
              <div className="results-classes">
                {Object.entries(result.all_predictions)
                  .sort(([, a], [, b]) => b - a)
                  .map(([name, prob]) => {
                    const clsInfo = DISEASE_INFO[name.toLowerCase()] || { icon: '❓', color: '#64748b' };
                    const pct = (prob * 100).toFixed(1);
                    const isTop = name.toLowerCase() === cls;
                    return (
                      <div className={`results-class-row ${isTop ? 'results-class-top' : ''}`} key={name}>
                        <span className="results-class-emoji">{clsInfo.icon}</span>
                        <span className="results-class-name">{name}</span>
                        <div className="results-class-bar">
                          <div
                            className="results-class-fill"
                            style={{ width: `${pct}%`, background: clsInfo.color }}
                          />
                        </div>
                        <span className="results-class-pct">{pct}%</span>
                      </div>
                    );
                  })}
              </div>
            </div>
          )}
        </div>

        {/* Right Column: Actions */}
        <div className="results-actions">
          {/* Treatment */}
          {result.treatment && result.treatment.length > 0 && (
            <div className="results-treatment-card card">
              <h3 className="results-section-title">💊 Recommended Treatment</h3>
              <ul className="results-treatment">
                {result.treatment.map((t, i) => (
                  <li key={i} className="results-treatment-item">
                    <span className="results-treatment-num">{i + 1}</span>
                    <span>{typeof t === 'object' ? t.name : t}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Prevention Tips */}
          {info.tips && info.tips.length > 0 && (
            <div className="results-tips-card card">
              <h3 className="results-section-title">🛡️ Prevention Tips</h3>
              <ul className="results-tips">
                {info.tips.map((tip, i) => (
                  <li key={i} className="results-tip-item">
                    <span className="results-tip-check">✓</span>
                    <span>{tip}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Note */}
          {result.note && (
            <div className="results-note card">
              <h3 className="results-section-title">ℹ️ Note</h3>
              <p className="results-note-text">{result.note}</p>
            </div>
          )}

          {/* Metadata */}
          <div className="results-meta card">
            <div className="results-meta-row">
              <span className="results-meta-label">Analyzed</span>
              <span>{result.created_at ? new Date(result.created_at).toLocaleString() : 'N/A'}</span>
            </div>
            <div className="results-meta-row">
              <span className="results-meta-label">Type</span>
              <span style={{ textTransform: 'capitalize' }}>{result.prediction_type || 'disease'}</span>
            </div>
            <div className="results-meta-row">
              <span className="results-meta-label">ID</span>
              <span style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>{id}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Results;
