import React from 'react';
import { Link } from 'react-router-dom';
import { FiCamera, FiShield, FiZap, FiDatabase, FiArrowRight } from 'react-icons/fi';
import './Landing.css';

const features = [
  {
    icon: <FiCamera />,
    title: 'AI Plant Scanning',
    desc: 'Snap a photo or upload an image to instantly detect plant diseases using our CNN model.',
  },
  {
    icon: <FiDatabase />,
    title: 'Compound Database',
    desc: 'Explore natural drug compounds sourced from plants, fungi, and bacteria.',
  },
  {
    icon: <FiZap />,
    title: 'Real-Time Results',
    desc: 'Get instant classification with confidence scores and treatment recommendations.',
  },
  {
    icon: <FiShield />,
    title: 'Secure Platform',
    desc: 'JWT authentication, encrypted data, and role-based access control.',
  },
];

function Landing() {
  return (
    <div className="landing">
      <div className="landing-bg-orb orb-a" aria-hidden="true" />
      <div className="landing-bg-orb orb-b" aria-hidden="true" />
      <div className="landing-bg-grid" aria-hidden="true" />

      {/* Hero */}
      <section className="hero">
        <nav className="hero-nav container">
          <div className="hero-brand">
            <span className="hero-logo">🌿</span>
            <span className="hero-brand-name">PlantGuard AI</span>
          </div>
          <div className="hero-links">
            <Link to="/login" className="btn btn-secondary">Log in</Link>
            <Link to="/register" className="btn btn-primary">Get Started</Link>
          </div>
        </nav>

        <div className="hero-content container">
          <div className="hero-badge">Research-grade vision for field-ready farming</div>
          <div className="hero-layout">
            <div className="hero-main">
              <h1 className="hero-title">
                Diagnose crop stress,
                <span className="hero-highlight"> map bio-compounds,</span>
                and act before yield drops.
              </h1>
              <p className="hero-desc">
                PlantGuard AI blends disease classification and natural compound intelligence into one
                fast workflow built for researchers, agronomists, and growers.
              </p>
              <div className="hero-actions">
                <Link to="/register" className="btn btn-primary btn-lg">
                  Open Diagnostic Studio <FiArrowRight />
                </Link>
                <Link to="/login" className="btn btn-secondary btn-lg">
                  Continue Session
                </Link>
              </div>
            </div>

            <aside className="hero-panel card" aria-label="Live capabilities">
              <h3>Live Capability Matrix</h3>
              <div className="hero-pill-row">
                <span className="hero-pill">Disease AI</span>
                <span className="hero-pill">Leaf Validation</span>
                <span className="hero-pill">Compound Signals</span>
              </div>
              <ul className="hero-panel-list">
                <li>Classifies 5 disease categories from leaf images</li>
                <li>Returns confidence and severity estimate</li>
                <li>Suggests remedy and treatment pathways</li>
              </ul>
            </aside>
          </div>

          <div className="hero-stats">
            <div className="hero-stat">
              <span className="hero-stat-value">95%+</span>
              <span className="hero-stat-label">Accuracy</span>
            </div>
            <div className="hero-stat">
              <span className="hero-stat-value">5</span>
              <span className="hero-stat-label">Disease Classes</span>
            </div>
            <div className="hero-stat">
              <span className="hero-stat-value">4</span>
              <span className="hero-stat-label">Compound Sources</span>
            </div>
            <div className="hero-stat">
              <span className="hero-stat-value">&lt;2s</span>
              <span className="hero-stat-label">Analysis Time</span>
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="features container">
        <h2 className="features-title">Platform Features</h2>
        <div className="features-grid">
          {features.map((f, i) => (
            <div className="feature-card card" key={i}>
              <div className="feature-icon">{f.icon}</div>
              <h3 className="feature-title">{f.title}</h3>
              <p className="feature-desc">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="insight-strip container">
        <div className="insight-chip">Built for field diagnostics</div>
        <div className="insight-chip">Transfer-learning based models</div>
        <div className="insight-chip">Fast REST API responses</div>
        <div className="insight-chip">Responsive web + mobile flow</div>
      </section>

      {/* How it works */}
      <section className="how-section container">
        <h2 className="features-title">How It Works</h2>
        <div className="steps">
          <div className="step">
            <div className="step-num">1</div>
            <h3>Upload Image</h3>
            <p>Take a photo of the plant or upload from your gallery.</p>
          </div>
          <div className="step">
            <div className="step-num">2</div>
            <h3>AI Analysis</h3>
            <p>Our CNN model analyzes the image using transfer learning.</p>
          </div>
          <div className="step">
            <div className="step-num">3</div>
            <h3>Get Results</h3>
            <p>Receive disease diagnosis, treatment plans, and compound info.</p>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="landing-footer">
        <div className="container">
          <p>&copy; 2026 PlantGuard AI — Plant Disease Detection &amp; Compound Classification</p>
        </div>
      </footer>
    </div>
  );
}

export default Landing;
