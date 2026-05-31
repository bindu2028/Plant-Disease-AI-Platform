import 'package:flutter/material.dart';

import '../utils/theme.dart';

class TreatmentsScreen extends StatefulWidget {
  const TreatmentsScreen({super.key});

  @override
  State<TreatmentsScreen> createState() => _TreatmentsScreenState();
}

class _TreatmentsScreenState extends State<TreatmentsScreen> {
  final TextEditingController _searchController = TextEditingController();

  final Map<String, _TreatmentGuide> _guides = {
    'bacteria': _TreatmentGuide(
      icon: '🦠',
      title: 'Bacterial Infection',
      color: AppColors.bacterial,
      summary: 'Spreads rapidly in humid conditions. Treat early to contain damage.',
      mild: const [
        'Remove infected leaves and keep area dry.',
        'Improve airflow around plants.',
        'Apply neem oil as early-stage support.',
      ],
      moderate: const [
        'Use copper-based bactericide.',
        'Disinfect tools between cuts.',
        'Avoid overhead watering.',
      ],
      severe: const [
        'Quarantine infected plants immediately.',
        'Apply systemic treatment where available.',
        'Destroy heavily infected plants to stop spread.',
      ],
    ),
    'fungi': _TreatmentGuide(
      icon: '🍄',
      title: 'Fungal Infection',
      color: AppColors.fungal,
      summary: 'Favored by wet foliage and poor ventilation.',
      mild: const [
        'Remove visibly affected leaves.',
        'Increase sunlight and ventilation.',
        'Start neem oil spray program.',
      ],
      moderate: const [
        'Apply fungicide (chlorothalonil/mancozeb).',
        'Water at root level only.',
        'Repeat treatment every 7 to 14 days.',
      ],
      severe: const [
        'Use systemic fungicide where suitable.',
        'Discard heavily infected plant material.',
        'Treat soil and sanitize containers.',
      ],
    ),
    'virus': _TreatmentGuide(
      icon: '🧬',
      title: 'Viral Infection',
      color: AppColors.viral,
      summary: 'No direct cure. Focus on isolation and vector control.',
      mild: const [
        'Isolate suspected plant immediately.',
        'Monitor symptom progression.',
        'Control aphids and whiteflies early.',
      ],
      moderate: const [
        'Remove confirmed infected plants.',
        'Disinfect all handling tools.',
        'Inspect nearby plants daily.',
      ],
      severe: const [
        'Clear all infected plants from plot.',
        'Deep-clean tools, trays, and surfaces.',
        'Restart with certified disease-free stock.',
      ],
    ),
    'pests': _TreatmentGuide(
      icon: '🐛',
      title: 'Pest Damage',
      color: AppColors.warning,
      summary: 'Look for chewing, webbing, and insect colonies.',
      mild: const [
        'Manually remove visible pests.',
        'Spray insecticidal soap.',
        'Add sticky traps for monitoring.',
      ],
      moderate: const [
        'Apply neem oil thoroughly.',
        'Prune heavily affected leaves.',
        'Repeat treatment every 5 to 7 days.',
      ],
      severe: const [
        'Apply systemic insecticide if needed.',
        'Treat nearby plants preventively.',
        'Start integrated pest management plan.',
      ],
    ),
    'healthy': _TreatmentGuide(
      icon: '🌿',
      title: 'Healthy Plant Care',
      color: AppColors.success,
      summary: 'Maintain plant vigor with consistent care and prevention.',
      mild: const [
        'Keep regular watering schedule.',
        'Remove dead leaves promptly.',
        'Inspect foliage weekly.',
      ],
      moderate: const [
        'Optimize soil nutrition and pH.',
        'Improve drainage and root space.',
        'Apply balanced fertilizer monthly.',
      ],
      severe: const [
        'Prepare for seasonal climate shifts.',
        'Apply preventive sprays before rainy periods.',
        'Plan crop rotation or replanting strategy.',
      ],
    ),
  };

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final query = _searchController.text.trim().toLowerCase();
    final items = _guides.entries.where((entry) {
      return entry.key.contains(query) ||
          entry.value.title.toLowerCase().contains(query) ||
          entry.value.summary.toLowerCase().contains(query);
    }).toList();

    return Scaffold(
      appBar: AppBar(title: const Text('Treatment Guide')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          TextField(
            controller: _searchController,
            onChanged: (_) => setState(() {}),
            decoration: InputDecoration(
              hintText: 'Search treatment guides',
              prefixIcon: const Icon(Icons.search),
              suffixIcon: _searchController.text.isEmpty
                  ? null
                  : IconButton(
                      icon: const Icon(Icons.clear),
                      onPressed: () => setState(() => _searchController.clear()),
                    ),
            ),
          ),
          const SizedBox(height: 12),
          if (items.isEmpty)
            const _GuideEmptyState()
          else
            ...items.map((entry) {
              final guide = entry.value;
              return Container(
                margin: const EdgeInsets.only(bottom: 10),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(12),
                  boxShadow: [
                    BoxShadow(
                      color: Colors.black.withOpacity(0.05),
                      blurRadius: 8,
                    ),
                  ],
                ),
                child: ExpansionTile(
                  title: Text('${guide.icon} ${guide.title}'),
                  subtitle: Text(guide.summary),
                  childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                  children: [
                    _section('Mild', guide.mild, guide.color),
                    _section('Moderate', guide.moderate, guide.color),
                    _section('Severe', guide.severe, guide.color),
                  ],
                ),
              );
            }),
        ],
      ),
    );
  }

  Widget _section(String title, List<String> points, Color color) {
    return Container(
      margin: const EdgeInsets.only(top: 10),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.08),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: TextStyle(color: color, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 8),
          ...points.map((point) => Padding(
                padding: const EdgeInsets.only(bottom: 6),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('• '),
                    Expanded(child: Text(point)),
                  ],
                ),
              )),
        ],
      ),
    );
  }
}

class _TreatmentGuide {
  final String icon;
  final String title;
  final Color color;
  final String summary;
  final List<String> mild;
  final List<String> moderate;
  final List<String> severe;

  const _TreatmentGuide({
    required this.icon,
    required this.title,
    required this.color,
    required this.summary,
    required this.mild,
    required this.moderate,
    required this.severe,
  });
}

class _GuideEmptyState extends StatelessWidget {
  const _GuideEmptyState();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: const Text(
        'No treatment guides matched your search.',
        style: TextStyle(color: AppColors.textSecondary),
      ),
    );
  }
}
