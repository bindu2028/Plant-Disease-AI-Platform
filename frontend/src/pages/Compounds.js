import React, { useState } from 'react';
import { FiSearch, FiChevronDown, FiChevronUp, FiExternalLink } from 'react-icons/fi';
import './Compounds.css';

// Compound data (matches compound_database.json from backend)
const compoundData = {
  plant: {
    label: '🌱 Plant',
    color: '#16a34a',
    categories: {
      Alkaloids: [
        { name: 'Morphine', source: 'Papaver somniferum', activity: 'Analgesic', status: 'FDA Approved' },
        { name: 'Quinine', source: 'Cinchona bark', activity: 'Antimalarial', status: 'FDA Approved' },
        { name: 'Vincristine', source: 'Catharanthus roseus', activity: 'Anticancer', status: 'FDA Approved' },
        { name: 'Caffeine', source: 'Coffea arabica', activity: 'CNS Stimulant', status: 'GRAS' },
      ],
      Terpenoids: [
        { name: 'Artemisinin', source: 'Artemisia annua', activity: 'Antimalarial', status: 'FDA Approved' },
        { name: 'Paclitaxel (Taxol)', source: 'Taxus brevifolia', activity: 'Anticancer', status: 'FDA Approved' },
      ],
      Flavonoids: [
        { name: 'Quercetin', source: 'Various fruits/vegetables', activity: 'Antioxidant', status: 'Supplement' },
        { name: 'EGCG', source: 'Camellia sinensis', activity: 'Antioxidant', status: 'Supplement' },
      ],
      Insecticides: [
        { name: 'Pyrethrin', source: 'Chrysanthemum cinerariifolium', activity: 'Insecticidal', status: 'EPA Approved' },
        { name: 'Azadirachtin (Neem)', source: 'Azadirachta indica', activity: 'Insecticidal / Antifungal', status: 'EPA Approved' },
      ],
    },
  },
  fungi: {
    label: '🍄 Fungi',
    color: '#9333ea',
    categories: {
      'Beta-Lactams': [
        { name: 'Penicillin', source: 'Penicillium chrysogenum', activity: 'Antimicrobial', status: 'FDA Approved' },
        { name: 'Cephalosporins', source: 'Acremonium chrysogenum', activity: 'Antimicrobial', status: 'FDA Approved' },
      ],
      Polyketides: [
        { name: 'Lovastatin', source: 'Aspergillus terreus', activity: 'Cholesterol-lowering', status: 'FDA Approved' },
        { name: 'Griseofulvin', source: 'Penicillium griseofulvum', activity: 'Antifungal', status: 'FDA Approved' },
      ],
      Peptides: [
        { name: 'Cyclosporine', source: 'Tolypocladium inflatum', activity: 'Immunosuppressant', status: 'FDA Approved' },
      ],
      Biocontrol: [
        { name: 'Trichoderma harzianum', source: 'Trichoderma species', activity: 'Antifungal / Growth Promoter', status: 'EPA Approved' },
        { name: 'Beauveria bassiana', source: 'Beauveria bassiana', activity: 'Bioinsecticide', status: 'EPA Approved' },
      ],
    },
  },
  bacteria: {
    label: '🦠 Bacteria',
    color: '#0891b2',
    categories: {
      Aminoglycosides: [
        { name: 'Streptomycin', source: 'Streptomyces griseus', activity: 'Antimicrobial', status: 'FDA Approved' },
        { name: 'Gentamicin', source: 'Micromonospora purpurea', activity: 'Antimicrobial', status: 'FDA Approved' },
      ],
      Glycopeptides: [
        { name: 'Vancomycin', source: 'Amycolatopsis orientalis', activity: 'Antimicrobial', status: 'FDA Approved' },
      ],
      Macrolides: [
        { name: 'Erythromycin', source: 'Saccharopolyspora erythraea', activity: 'Antimicrobial', status: 'FDA Approved' },
        { name: 'Azithromycin', source: 'Semi-synthetic', activity: 'Antimicrobial', status: 'FDA Approved' },
      ],
      Antitumor: [
        { name: 'Bleomycin', source: 'Streptomyces verticillus', activity: 'Anticancer', status: 'FDA Approved' },
        { name: 'Doxorubicin', source: 'Streptomyces peucetius', activity: 'Anticancer', status: 'FDA Approved' },
      ],
      Biocontrol: [
        { name: 'Bt (Bacillus thuringiensis)', source: 'Bacillus thuringiensis', activity: 'Bioinsecticide', status: 'EPA Approved' },
        { name: 'Bacillus subtilis', source: 'Bacillus subtilis', activity: 'Antifungal / Growth Promoter', status: 'EPA Approved' },
      ],
    },
  },
  virus: {
    label: '🧬 Virus',
    color: '#dc2626',
    categories: {
      'Virus-Related Compounds': [
        { name: 'Ribavirin', source: 'Synthetic (antiviral)', activity: 'Broad-spectrum Antiviral', status: 'FDA Approved' },
        { name: 'Oseltamivir', source: 'Shikimic acid (Illicium verum)', activity: 'Antiviral (Influenza)', status: 'FDA Approved' },
      ],
      'Plant Antivirals': [
        { name: 'Salicylic acid', source: 'Salix species (Willow bark)', activity: 'Systemic Acquired Resistance', status: 'Research' },
        { name: 'Chitosan', source: 'Crustacean shells / Fungi', activity: 'Antiviral / Elicitor', status: 'EPA Approved' },
      ],
      'Resistance Inducers': [
        { name: 'Harpin protein', source: 'Erwinia amylovora', activity: 'Induces plant defense', status: 'EPA Approved' },
        { name: 'Laminarin', source: 'Laminaria digitata (Brown algae)', activity: 'Elicitor / Antiviral', status: 'EU Approved' },
      ],
    },
  },
};

function Compounds() {
  const [search, setSearch] = useState('');
  const [activeSource, setActiveSource] = useState('plant');
  const [expandedCat, setExpandedCat] = useState(null);
  const [smiles, setSmiles] = useState('');
  const [smilesResult, setSmilesResult] = useState(null);
  const [smilesLoading, setSmilesLoading] = useState(false);
  const [smilesError, setSmilesError] = useState(null);

  const data = compoundData[activeSource];

  const filteredCategories = Object.entries(data.categories).reduce((acc, [cat, compounds]) => {
    const filtered = compounds.filter(
      (c) =>
        c.name.toLowerCase().includes(search.toLowerCase()) ||
        c.source.toLowerCase().includes(search.toLowerCase()) ||
        c.activity.toLowerCase().includes(search.toLowerCase())
    );
    if (filtered.length > 0) acc[cat] = filtered;
    return acc;
  }, {});

  return (
    <div className="compounds-page fade-in">
      {/* SMILES input */}
      <div className="card compounds-smiles-card">
        <h3>Predict Compound from SMILES</h3>
        <textarea
          placeholder="Paste SMILES string here (e.g. CC(=O)O)")
          className="form-input compounds-smiles-input"
          value={smiles}
          onChange={(e) => setSmiles(e.target.value)}
          rows={3}
        />
        <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
          <button
            className="btn btn-primary"
            onClick={async () => {
              setSmilesError(null);
              setSmilesResult(null);
              if (!smiles.trim()) {
                setSmilesError('Please enter a SMILES string');
                return;
              }
              setSmilesLoading(true);
              try {
                // call protected endpoint via frontend API service
                const api = (await import('../services/api')).predictionService;
                const res = await api.predictCompoundBySmiles(smiles.trim());
                setSmilesResult(res.data.result || res.data);
              } catch (err) {
                setSmilesError(err?.response?.data?.error || err.message || String(err));
              } finally {
                setSmilesLoading(false);
              }
            }}
            disabled={smilesLoading}
          >
            {smilesLoading ? 'Predicting…' : 'Predict from SMILES'}
          </button>
          <button className="btn" onClick={() => { setSmiles(''); setSmilesResult(null); setSmilesError(null); }}>
            Clear
          </button>
        </div>

        {smilesError && <div className="text-error" style={{ marginTop: 8 }}>{smilesError}</div>}
        {smilesResult && (
          <div className="card compounds-smiles-result" style={{ marginTop: 12 }}>
            <strong>Classification:</strong> {smilesResult.classification || smilesResult.prediction?.label || 'unknown'}
            <div><strong>Confidence:</strong> {smilesResult.confidence ?? (smilesResult.prediction?.probs ? Math.max(...smilesResult.prediction.probs).toFixed(3) : 'n/a')}</div>
            {smilesResult.all_predictions && (
              <div style={{ marginTop: 6 }}>
                <strong>All predictions:</strong>
                <pre style={{ whiteSpace: 'pre-wrap', marginTop: 6 }}>{JSON.stringify(smilesResult.all_predictions, null, 2)}</pre>
              </div>
            )}
          </div>
        )}
      </div>
      <div className="compounds-header">
        <h2>Natural Drug Compounds</h2>
        <p className="compounds-subtitle">
          Explore bioactive compounds sourced from plants, fungi, bacteria, and virus-related treatments
        </p>
      </div>

      {/* Search */}
      <div className="compounds-search">
        <FiSearch className="compounds-search-icon" />
        <input
          type="text"
          className="form-input compounds-search-input"
          placeholder="Search compounds, sources, or activities..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {/* Source tabs */}
      <div className="compounds-tabs">
        {Object.entries(compoundData).map(([key, val]) => (
          <button
            key={key}
            className={`compounds-tab ${activeSource === key ? 'active' : ''}`}
            onClick={() => { setActiveSource(key); setExpandedCat(null); }}
            style={activeSource === key ? { borderColor: val.color, color: val.color } : {}}
          >
            {val.label}
          </button>
        ))}
      </div>

      {/* Compound categories */}
      <div className="compounds-list">
        {Object.keys(filteredCategories).length === 0 ? (
          <div className="compounds-empty card">
            <p>No compounds found matching &quot;{search}&quot;</p>
          </div>
        ) : (
          Object.entries(filteredCategories).map(([cat, compounds]) => (
            <div className="compounds-category card" key={cat}>
              <button
                className="compounds-cat-header"
                onClick={() => setExpandedCat(expandedCat === cat ? null : cat)}
              >
                <div>
                  <h3 className="compounds-cat-title">{cat}</h3>
                  <span className="compounds-cat-count">{compounds.length} compound{compounds.length !== 1 ? 's' : ''}</span>
                </div>
                {expandedCat === cat ? <FiChevronUp /> : <FiChevronDown />}
              </button>

              {expandedCat === cat && (
                <div className="compounds-table-wrap">
                  <table className="compounds-table">
                    <thead>
                      <tr>
                        <th>Compound</th>
                        <th>Source Organism</th>
                        <th>Bioactivity</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {compounds.map((c, i) => (
                        <tr key={i}>
                          <td className="compound-name">{c.name}</td>
                          <td className="compound-source"><em>{c.source}</em></td>
                          <td>
                            <span className="badge badge-info">{c.activity}</span>
                          </td>
                          <td>
                            <span className={`badge ${
                              c.status === 'FDA Approved' ? 'badge-success' : 'badge-warning'
                            }`}>
                              {c.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default Compounds;
