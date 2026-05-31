import 'package:flutter/material.dart';

import '../utils/theme.dart';
import '../services/api_service.dart';

class CompoundsScreen extends StatefulWidget {
  const CompoundsScreen({super.key});

  @override
  State<CompoundsScreen> createState() => _CompoundsScreenState();
}

class _CompoundsScreenState extends State<CompoundsScreen> {
  final TextEditingController _searchController = TextEditingController();
  String _activeSource = 'plant';
  bool _isPredicting = false;

  final Map<String, _CompoundSource> _sources = {
    'plant': _CompoundSource(
      label: 'Plant',
      icon: Icons.eco,
      color: AppColors.success,
      categories: {
        'Alkaloids': const [
          _CompoundRow('Morphine', 'Papaver somniferum', 'Analgesic', 'FDA Approved'),
          _CompoundRow('Quinine', 'Cinchona bark', 'Antimalarial', 'FDA Approved'),
          _CompoundRow('Caffeine', 'Coffea arabica', 'CNS Stimulant', 'GRAS'),
        ],
        'Terpenoids': const [
          _CompoundRow('Artemisinin', 'Artemisia annua', 'Antimalarial', 'FDA Approved'),
          _CompoundRow('Paclitaxel', 'Taxus brevifolia', 'Anticancer', 'FDA Approved'),
        ],
      },
    ),
    'fungi': _CompoundSource(
      label: 'Fungi',
      icon: Icons.spa,
      color: AppColors.fungal,
      categories: {
        'Beta-Lactams': const [
          _CompoundRow('Penicillin', 'Penicillium chrysogenum', 'Antimicrobial', 'FDA Approved'),
          _CompoundRow('Cephalosporins', 'Acremonium chrysogenum', 'Antimicrobial', 'FDA Approved'),
        ],
        'Polyketides': const [
          _CompoundRow('Lovastatin', 'Aspergillus terreus', 'Cholesterol-lowering', 'FDA Approved'),
        ],
      },
    ),
    'bacteria': _CompoundSource(
      label: 'Bacteria',
      icon: Icons.bug_report,
      color: AppColors.bacterial,
      categories: {
        'Aminoglycosides': const [
          _CompoundRow('Streptomycin', 'Streptomyces griseus', 'Antimicrobial', 'FDA Approved'),
          _CompoundRow('Gentamicin', 'Micromonospora purpurea', 'Antimicrobial', 'FDA Approved'),
        ],
        'Biocontrol': const [
          _CompoundRow('Bacillus thuringiensis', 'Bacillus thuringiensis', 'Bioinsecticide', 'EPA Approved'),
          _CompoundRow('Bacillus subtilis', 'Bacillus subtilis', 'Growth Promoter', 'EPA Approved'),
        ],
      },
    ),
  };

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final source = _sources[_activeSource]!;
    final query = _searchController.text.trim().toLowerCase();

    final filteredCategories = <String, List<_CompoundRow>>{};
    source.categories.forEach((category, rows) {
      final filteredRows = rows.where((row) {
        return row.name.toLowerCase().contains(query) ||
            row.source.toLowerCase().contains(query) ||
            row.activity.toLowerCase().contains(query);
      }).toList();
      if (filteredRows.isNotEmpty) {
        filteredCategories[category] = filteredRows;
      }
    });

    return Scaffold(
      appBar: AppBar(title: const Text('Compounds')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const SizedBox(height: 8),
          // SMILES quick-predict card
          Card(
            margin: const EdgeInsets.only(bottom: 12),
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Predict from SMILES', style: TextStyle(fontWeight: FontWeight.bold)),
                  const SizedBox(height: 8),
                  TextField(
                    controller: _searchController,
                    decoration: const InputDecoration(hintText: 'Enter SMILES (e.g. CC(=O)O)'),
                    maxLines: 2,
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      ElevatedButton(
                        onPressed: _isPredicting
                            ? null
                            : () async {
                                final smiles = _searchController.text.trim();
                                if (smiles.isEmpty) return;
                                setState(() => _isPredicting = true);
                                try {
                                  ApiService().init();
                                  final res = await ApiService().predictCompoundBySmiles(smiles);
                                  if (res != null && res['result'] != null) {
                                    final r = res['result'];
                                    showDialog(
                                      context: context,
                                      builder: (_) => AlertDialog(
                                        title: const Text('Prediction'),
                                        content: Text('Classification: ${r['classification']}\nConfidence: ${r['confidence'] ?? 'n/a'}'),
                                        actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('OK'))],
                                      ),
                                    );
                                  }
                                } catch (e) {
                                  showDialog(
                                    context: context,
                                    builder: (_) => AlertDialog(
                                      title: const Text('Prediction failed'),
                                      content: Text(
                                        'Could not perform prediction. Check network and backend settings, or validate the SMILES text.\n\nDetails: ${e.toString()}',
                                        maxLines: 6,
                                        overflow: TextOverflow.ellipsis,
                                      ),
                                      actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('OK'))],
                                    ),
                                  );
                                } finally {
                                  setState(() => _isPredicting = false);
                                }
                              },
                        child: _isPredicting
                            ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2))
                            : const Text('Predict'),
                      ),
                      const SizedBox(width: 8),
                      OutlinedButton(onPressed: () => _searchController.clear(), child: const Text('Clear')),
                    ],
                  )
                ],
              ),
            ),
          ),
          TextField(
            controller: _searchController,
            decoration: InputDecoration(
              prefixIcon: const Icon(Icons.search),
              hintText: 'Search compounds, source, or activity',
              suffixIcon: _searchController.text.isEmpty
                  ? null
                  : IconButton(
                      icon: const Icon(Icons.clear),
                      onPressed: () {
                        setState(() => _searchController.clear());
                      },
                    ),
            ),
            onChanged: (_) => setState(() {}),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: _sources.entries.map((entry) {
              final isActive = entry.key == _activeSource;
              final item = entry.value;
              return ChoiceChip(
                selected: isActive,
                label: Text(item.label),
                avatar: Icon(item.icon, size: 18, color: isActive ? item.color : Colors.grey),
                onSelected: (_) => setState(() => _activeSource = entry.key),
              );
            }).toList(),
          ),
          const SizedBox(height: 16),
          if (filteredCategories.isEmpty)
            const _EmptyState(message: 'No compounds matched your search.')
          else
            ...filteredCategories.entries.map((entry) {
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
                  title: Text(entry.key, style: const TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: Text('${entry.value.length} compounds'),
                  children: entry.value.map((compound) {
                    return ListTile(
                      title: Text(compound.name),
                      subtitle: Text('${compound.source}\n${compound.activity}'),
                      isThreeLine: true,
                      trailing: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                        decoration: BoxDecoration(
                          color: source.color.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          compound.status,
                          style: TextStyle(
                            fontSize: 10,
                            color: source.color,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    );
                  }).toList(),
                ),
              );
            }),
        ],
      ),
    );
  }
}

class _CompoundSource {
  final String label;
  final IconData icon;
  final Color color;
  final Map<String, List<_CompoundRow>> categories;

  const _CompoundSource({
    required this.label,
    required this.icon,
    required this.color,
    required this.categories,
  });
}

class _CompoundRow {
  final String name;
  final String source;
  final String activity;
  final String status;

  const _CompoundRow(this.name, this.source, this.activity, this.status);
}

class _EmptyState extends StatelessWidget {
  final String message;

  const _EmptyState({required this.message});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Text(
        message,
        style: const TextStyle(color: AppColors.textSecondary),
      ),
    );
  }
}
