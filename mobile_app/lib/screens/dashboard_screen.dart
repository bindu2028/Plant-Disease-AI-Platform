import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../providers/auth_provider.dart';
import '../providers/prediction_provider.dart';
import '../utils/advanced_effects.dart';
import '../utils/theme.dart';

class DashboardScreen extends StatefulWidget {
  final VoidCallback onOpenScan;
  final VoidCallback onOpenHistory;
  final VoidCallback onOpenTreatments;
  final VoidCallback onOpenCompounds;

  const DashboardScreen({
    super.key,
    required this.onOpenScan,
    required this.onOpenHistory,
    required this.onOpenTreatments,
    required this.onOpenCompounds,
  });

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      Provider.of<PredictionProvider>(context, listen: false).loadHistory();
    });
  }

  @override
  Widget build(BuildContext context) {
    final user = Provider.of<AuthProvider>(context).user;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard'),
      ),
      body: Consumer<PredictionProvider>(
        builder: (context, provider, _) {
          final predictions = provider.history;
          final total = predictions.length;
          final healthy = predictions
              .where((p) => p.predictedClass.toLowerCase() == 'healthy')
              .length;
          final diseased = total - healthy;
          final averageConfidence = total == 0
              ? 0
              : ((predictions.map((p) => p.confidence).reduce((a, b) => a + b) /
                          total) *
                      100)
                  .round();

          final categoryCounts = <String, int>{};
          for (final prediction in predictions) {
            final key = prediction.predictedClass.toLowerCase();
            categoryCounts[key] = (categoryCounts[key] ?? 0) + 1;
          }

          final sortedCategories = categoryCounts.entries.toList()
            ..sort((a, b) => b.value.compareTo(a.value));

          return RefreshIndicator(
            onRefresh: () => provider.loadHistory(),
            child: ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    gradient: const LinearGradient(
                      colors: [AppColors.primary, AppColors.primaryLight],
                    ),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Hello, ${user?.fullName ?? user?.username ?? 'Researcher'}',
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 22,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const SizedBox(height: 6),
                      const Text(
                        'Analyze plant health, view trends, and act quickly.',
                        style: TextStyle(color: Colors.white70),
                      ),
                      const SizedBox(height: 14),
                      ElevatedButton.icon(
                        onPressed: widget.onOpenScan,
                        icon: const Icon(Icons.camera_alt),
                        label: const Text('Upload Image'),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.white,
                          foregroundColor: AppColors.primary,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 20),
                const Text(
                  'Key Metrics',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: _metricCard(
                        title: 'Total Scans',
                        value: '$total',
                        icon: Icons.analytics,
                        color: AppColors.primary,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _metricCard(
                        title: 'Healthy',
                        value: '$healthy',
                        icon: Icons.favorite,
                        color: AppColors.success,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: _metricCard(
                        title: 'Issues',
                        value: '$diseased',
                        icon: Icons.warning_amber,
                        color: AppColors.warning,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: _metricCard(
                        title: 'Avg Confidence',
                        value: '$averageConfidence%',
                        icon: Icons.track_changes,
                        color: AppColors.accent,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 20),
                const Text(
                  'Quick Actions',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 12),
                _actionTile(
                  icon: Icons.camera_alt,
                  title: 'Upload Image to Analyze',
                  subtitle: 'Capture or upload an image to analyze.',
                  onTap: widget.onOpenScan,
                ),
                _actionTile(
                  icon: Icons.history,
                  title: 'View Scan History',
                  subtitle: 'Review previous predictions and confidence.',
                  onTap: widget.onOpenHistory,
                ),
                _actionTile(
                  icon: Icons.science,
                  title: 'Explore Compounds',
                  subtitle: 'Browse natural compounds by source.',
                  onTap: widget.onOpenCompounds,
                ),
                _actionTile(
                  icon: Icons.healing,
                  title: 'Treatment Guide',
                  subtitle: 'Get practical treatment recommendations.',
                  onTap: widget.onOpenTreatments,
                ),
                const SizedBox(height: 20),
                const Text(
                  'Disease Distribution',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 12),
                if (sortedCategories.isEmpty)
                  _emptyCard('No scan history yet. Complete your first scan to see insights.')
                else
                  ...sortedCategories.map((entry) {
                    final ratio = total == 0 ? 0.0 : entry.value / total;
                    return Container(
                      margin: const EdgeInsets.only(bottom: 10),
                      padding: const EdgeInsets.all(12),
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
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Text(
                                entry.key.toUpperCase(),
                                style: const TextStyle(fontWeight: FontWeight.w600),
                              ),
                              Text('${entry.value} scans'),
                            ],
                          ),
                          const SizedBox(height: 8),
                          LinearProgressIndicator(
                            value: ratio,
                            color: AppColors.primary,
                            backgroundColor: Colors.grey.shade200,
                          ),
                        ],
                      ),
                    );
                  }),
              ],
            ),
          );
        },
      ),
    );
  }

  Widget _metricCard({
    required String title,
    required String value,
    required IconData icon,
    required Color color,
  }) {
    return DepthShadow(
      depth: ShadowDepth.medium,
      borderRadius: BorderRadius.circular(14),
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(14),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: color.withValues(alpha: 0.12),
                borderRadius: BorderRadius.circular(10),
              ),
              child: AdvancedAnimatedIcon(
                icon: icon,
                color: color,
                size: 20,
                animationType: AnimationType.bounce,
                duration: const Duration(milliseconds: 1200),
              ),
            ),
            const SizedBox(height: 10),
            Text(value, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
            const SizedBox(height: 4),
            Text(title, style: const TextStyle(color: AppColors.textSecondary)),
          ],
        ),
      ),
    );
  }

  Widget _actionTile({
    required IconData icon,
    required String title,
    required String subtitle,
    required VoidCallback onTap,
  }) {
    return DepthShadow(
      depth: ShadowDepth.light,
      borderRadius: BorderRadius.circular(12),
      child: Container(
        margin: const EdgeInsets.only(bottom: 10),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(12),
        ),
        child: ListTile(
          leading: AdvancedAnimatedIcon(
            icon: icon,
            color: AppColors.primary,
            animationType: AnimationType.rotate,
            duration: const Duration(seconds: 3),
          ),
          title: Text(title),
          subtitle: Text(subtitle),
          trailing: const Icon(Icons.chevron_right),
          onTap: onTap,
        ),
      ),
    );
  }

  Widget _emptyCard(String message) {
    return Container(
      padding: const EdgeInsets.all(16),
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
