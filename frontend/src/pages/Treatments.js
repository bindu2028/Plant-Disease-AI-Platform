import React, { useState } from 'react';
import { FiSearch, FiChevronDown, FiChevronUp } from 'react-icons/fi';
import './Treatments.css';

const TREATMENTS = {
  bacteria: {
    icon: '🦠',
    color: '#dc2626',
    label: 'Bacterial Infection',
    description: 'Bacterial diseases cause water-soaked spots, wilting, and soft rot. They spread rapidly in warm, humid conditions through water splash, contaminated tools, and wounds.',
    symptoms: ['Water-soaked lesions on leaves', 'Brown or black spots with yellow halos', 'Wilting despite adequate watering', 'Foul-smelling soft rot', 'Oozing from infected areas'],
    causes: ['Overwatering and poor drainage', 'Warm humid environments', 'Wounds from pruning or insects', 'Contaminated tools or soil', 'Overcrowded planting'],
    treatments: {
      mild: {
        label: 'Mild (Early Stage)',
        steps: [
          'Remove affected leaves immediately and discard them (do not compost)',
          'Improve air circulation by spacing plants further apart',
          'Reduce watering frequency — let soil dry between waterings',
          'Apply neem oil spray as a mild bactericide',
          'Monitor surrounding plants for early signs of infection',
        ],
      },
      moderate: {
        label: 'Moderate (Spreading)',
        steps: [
          'Apply copper-based bactericide (Bordeaux mixture or copper hydroxide)',
          'Remove and destroy all infected plant parts',
          'Disinfect pruning tools with 10% bleach solution between cuts',
          'Ensure proper spacing between plants for airflow',
          'Switch to drip irrigation — avoid wetting leaves',
          'Apply treatment every 7–10 days until symptoms stop',
        ],
      },
      severe: {
        label: 'Severe (Advanced)',
        steps: [
          'Apply systemic bactericide such as streptomycin sulfate',
          'Quarantine infected plants from healthy ones immediately',
          'Remove and burn severely infected plants to prevent spread',
          'Treat surrounding soil with bactericide',
          'Treat nearby plants preventively with copper spray',
          'Consider replanting with disease-resistant varieties',
        ],
      },
    },
    prevention: [
      'Use disease-free seeds and transplants',
      'Rotate crops to different areas each season',
      'Avoid working with plants when foliage is wet',
      'Sterilize tools before and after use',
      'Maintain proper plant spacing for air circulation',
      'Use drip irrigation instead of overhead watering',
    ],
  },
  fungi: {
    icon: '🍄',
    color: '#9333ea',
    label: 'Fungal Infection',
    description: 'Fungal diseases appear as spots, mold, mildew, or rust on leaves. They thrive in damp, poorly ventilated environments and spread through spores carried by wind and water.',
    symptoms: ['Powdery white or gray coating on leaves', 'Black, brown, or rust-colored spots', 'Yellowing and wilting of leaves', 'Fuzzy mold growth on soil or stems', 'Premature leaf drop'],
    causes: ['Excessive moisture and humidity', 'Poor air circulation', 'Overcrowded planting', 'Wet foliage from overhead watering', 'Infected plant debris left in soil'],
    treatments: {
      mild: {
        label: 'Mild (Early Stage)',
        steps: [
          'Remove affected leaves and dispose of them properly',
          'Improve ventilation around plants',
          'Apply neem oil spray (mix 2 tsp neem oil per liter of water)',
          'Reduce humidity by watering in the morning',
          'Ensure adequate spacing between plants',
        ],
      },
      moderate: {
        label: 'Moderate (Spreading)',
        steps: [
          'Apply fungicide containing chlorothalonil or mancozeb',
          'Remove and destroy all infected plant debris',
          'Improve drainage — repot if soil stays too wet',
          'Water at soil level, never on foliage',
          'Apply fungicide every 7–14 days until controlled',
          'Add mulch to prevent spore splash from soil',
        ],
      },
      severe: {
        label: 'Severe (Advanced)',
        steps: [
          'Apply systemic fungicide (thiophanate-methyl or propiconazole)',
          'Remove and burn all heavily infected plant material',
          'Treat soil with fungicide drench',
          'Replace heavily infected plants entirely',
          'Implement a preventive fungicide schedule for remaining plants',
          'Consider soil solarization for garden beds',
        ],
      },
    },
    prevention: [
      'Water plants at the base, not overhead',
      'Ensure good air circulation with proper spacing',
      'Remove dead plant material promptly',
      'Use resistant plant varieties when available',
      'Apply preventive fungicide before rainy seasons',
      'Avoid over-fertilizing with nitrogen',
    ],
  },
  virus: {
    icon: '🧬',
    color: '#ea580c',
    label: 'Viral Infection',
    description: 'Plant viruses cause mosaic patterns, yellowing, stunted growth, and leaf curling. They are spread by insects (aphids, whiteflies) and contaminated tools. There is no cure once infected.',
    symptoms: ['Mosaic or mottled patterns on leaves', 'Leaf curling and distortion', 'Stunted or abnormal growth', 'Yellow streaks or ring spots', 'Overall plant decline'],
    causes: ['Insect vectors (aphids, whiteflies, thrips)', 'Contaminated gardening tools', 'Infected seed or plant material', 'Mechanical transmission through handling', 'Nematodes in soil'],
    treatments: {
      mild: {
        label: 'Mild (Suspected)',
        steps: [
          'Isolate the suspected plant from others immediately',
          'Monitor for 1–2 weeks to confirm viral symptoms',
          'Control insect populations with insecticidal soap',
          'Avoid handling healthy plants after touching suspected ones',
          'Set up sticky traps to monitor insect vectors',
        ],
      },
      moderate: {
        label: 'Moderate (Confirmed)',
        steps: [
          'Remove and destroy confirmed infected plants (do NOT compost)',
          'Apply systemic insecticide to control virus-carrying vectors',
          'Disinfect all tools with 10% bleach or trisodium phosphate',
          'Use reflective mulches to repel insect vectors',
          'Inspect all nearby plants carefully for early symptoms',
          'Replace with virus-resistant varieties if available',
        ],
      },
      severe: {
        label: 'Severe (Widespread)',
        steps: [
          'Remove and burn ALL infected plants immediately',
          'Apply broad-spectrum systemic insecticide to entire area',
          'Quarantine the growing area — do not introduce new plants',
          'Disinfect all tools, pots, and growing surfaces',
          'Test soil for nematodes that may transmit viruses',
          'Start fresh with certified disease-free seeds/transplants',
        ],
      },
    },
    prevention: [
      'Use certified disease-free seeds and plants',
      'Control aphids, whiteflies, and thrips proactively',
      'Disinfect tools between plants with bleach solution',
      'Use row covers to exclude insect vectors',
      'Plant virus-resistant cultivars when available',
      'Remove weeds that can harbor viruses',
    ],
  },
  pests: {
    icon: '🐛',
    color: '#ca8a04',
    label: 'Pest Damage',
    description: 'Pest damage includes chewed leaves, holes, discoloration, and webbing. Common pests include aphids, spider mites, caterpillars, whiteflies, and mealybugs.',
    symptoms: ['Holes or chewed edges on leaves', 'Sticky residue (honeydew) on leaves', 'Fine webbing on undersides of leaves', 'Visible insects or larvae on plant', 'Yellowing or curling leaves'],
    causes: ['Warm weather favoring insect reproduction', 'Lack of beneficial predator insects', 'Over-fertilizing attracting pests', 'Stressed or weak plants', 'Nearby infested plants'],
    treatments: {
      mild: {
        label: 'Mild (Few Pests)',
        steps: [
          'Physically remove visible insects by hand or with a water spray',
          'Apply insecticidal soap spray to affected areas',
          'Introduce beneficial insects like ladybugs or lacewings',
          'Set up yellow sticky traps near affected plants',
          'Inspect plants daily and remove pests on sight',
        ],
      },
      moderate: {
        label: 'Moderate (Infestation)',
        steps: [
          'Apply neem oil spray thoroughly (cover both sides of leaves)',
          'Use pyrethrin-based insecticide for immediate knockdown',
          'Remove heavily infested leaves and branches',
          'Check for and remove pest eggs on leaf undersides',
          'Apply Bacillus thuringiensis (Bt) for caterpillar control',
          'Repeat treatment every 5–7 days for 3 cycles',
        ],
      },
      severe: {
        label: 'Severe (Heavy Infestation)',
        steps: [
          'Apply systemic insecticide (imidacloprid or acetamiprid)',
          'Remove and destroy severely damaged plants',
          'Treat entire garden area including soil surface',
          'Use horticultural oil to suffocate overwintering pests',
          'Consider professional pest control for persistent problems',
          'Implement integrated pest management (IPM) plan',
        ],
      },
    },
    prevention: [
      'Inspect new plants before introducing to garden',
      'Maintain plant health — healthy plants resist pests better',
      'Encourage beneficial insects with diverse plantings',
      'Use companion planting (basil, marigolds) to repel pests',
      'Keep garden clean of debris where pests hide',
      'Rotate crops to break pest life cycles',
    ],
  },
  healthy: {
    icon: '🌿',
    color: '#16a34a',
    label: 'Healthy Plant Care',
    description: 'Your plant is healthy! Maintain it with proper care routines. Prevention is always better than cure — follow these guidelines to keep your plants thriving.',
    symptoms: ['Vibrant green foliage', 'Strong stem growth', 'Regular flowering/fruiting', 'No spots or discoloration', 'Active new growth'],
    causes: ['Good soil nutrition', 'Proper watering schedule', 'Adequate sunlight', 'Good air circulation', 'Disease prevention practices'],
    treatments: {
      mild: {
        label: 'Routine Care',
        steps: [
          'Water consistently — check soil moisture before watering',
          'Fertilize every 2–4 weeks during growing season',
          'Prune dead or yellowing leaves regularly',
          'Rotate pots for even light exposure',
          'Clean leaves gently to remove dust',
        ],
      },
      moderate: {
        label: 'Growth Optimization',
        steps: [
          'Test soil pH and adjust if needed (most plants prefer 6.0–7.0)',
          'Add organic compost to enrich soil nutrients',
          'Ensure proper drainage — root rot kills healthy plants',
          'Provide supports for tall or climbing varieties',
          'Apply balanced fertilizer (10-10-10) monthly',
          'Repot when roots outgrow the container',
        ],
      },
      severe: {
        label: 'Seasonal Preparation',
        steps: [
          'Prepare plants for seasonal transitions (harden off before transplanting)',
          'Apply preventive fungicide before rainy seasons',
          'Mulch garden beds to regulate soil temperature',
          'Install drip irrigation for consistent watering',
          'Plan crop rotation for next growing season',
          'Stock up on organic pest deterrents',
        ],
      },
    },
    prevention: [
      'Maintain consistent watering schedule',
      'Provide 6+ hours of appropriate sunlight',
      'Feed with balanced fertilizer regularly',
      'Inspect plants weekly for early problem signs',
      'Keep garden clean and weed-free',
      'Use quality potting mix with good drainage',
    ],
  },
};

function Treatments() {
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedCard, setExpandedCard] = useState(null);
  const [expandedSeverity, setExpandedSeverity] = useState({});

  const toggleCard = (key) => {
    setExpandedCard(expandedCard === key ? null : key);
  };

  const toggleSeverity = (key) => {
    setExpandedSeverity((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const entries = Object.entries(TREATMENTS).filter(([key, val]) =>
    val.label.toLowerCase().includes(searchQuery.toLowerCase()) ||
    key.includes(searchQuery.toLowerCase())
  );

  return (
    <div className="treatments-page fade-in">
      <div className="treatments-header">
        <div>
          <h2>Disease Treatment Guide</h2>
          <p className="treatments-subtitle">Comprehensive treatment plans for every condition</p>
        </div>
      </div>

      <div className="treatments-search">
        <FiSearch className="treatments-search-icon" />
        <input
          type="text"
          placeholder="Search diseases..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="treatments-search-input"
        />
      </div>

      <div className="treatments-list">
        {entries.map(([key, disease]) => {
          const isExpanded = expandedCard === key;
          return (
            <div className="treatment-card card" key={key}>
              <button className="treatment-card-header" onClick={() => toggleCard(key)}>
                <div className="treatment-card-icon" style={{ background: `${disease.color}15`, color: disease.color }}>
                  <span>{disease.icon}</span>
                </div>
                <div className="treatment-card-info">
                  <h3 className="treatment-card-name">{disease.label}</h3>
                  <p className="treatment-card-desc">{disease.description}</p>
                </div>
                <span className="treatment-card-toggle">
                  {isExpanded ? <FiChevronUp /> : <FiChevronDown />}
                </span>
              </button>

              {isExpanded && (
                <div className="treatment-card-body fade-in">
                  {/* Symptoms */}
                  <div className="treatment-section">
                    <h4>🔍 Symptoms</h4>
                    <ul className="treatment-list">
                      {disease.symptoms.map((s, i) => <li key={i}>{s}</li>)}
                    </ul>
                  </div>

                  {/* Causes */}
                  <div className="treatment-section">
                    <h4>⚠️ Common Causes</h4>
                    <ul className="treatment-list">
                      {disease.causes.map((c, i) => <li key={i}>{c}</li>)}
                    </ul>
                  </div>

                  {/* Treatment by severity */}
                  <div className="treatment-section">
                    <h4>💊 Treatment Plans</h4>
                    {Object.entries(disease.treatments).map(([sevKey, sev]) => {
                      const sevExpanded = expandedSeverity[`${key}-${sevKey}`];
                      const sevColors = { mild: '#16a34a', moderate: '#ea580c', severe: '#dc2626' };
                      return (
                        <div className="treatment-severity-block" key={sevKey}>
                          <button
                            className="treatment-severity-header"
                            onClick={() => toggleSeverity(`${key}-${sevKey}`)}
                          >
                            <span className="treatment-severity-dot" style={{ background: sevColors[sevKey] || '#64748b' }} />
                            <span className="treatment-severity-label">{sev.label}</span>
                            <span className="treatment-severity-toggle">
                              {sevExpanded ? <FiChevronUp /> : <FiChevronDown />}
                            </span>
                          </button>
                          {sevExpanded && (
                            <ol className="treatment-steps fade-in">
                              {sev.steps.map((step, i) => <li key={i}>{step}</li>)}
                            </ol>
                          )}
                        </div>
                      );
                    })}
                  </div>

                  {/* Prevention */}
                  <div className="treatment-section">
                    <h4>🛡️ Prevention Tips</h4>
                    <ul className="treatment-list">
                      {disease.prevention.map((p, i) => <li key={i}>{p}</li>)}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default Treatments;
