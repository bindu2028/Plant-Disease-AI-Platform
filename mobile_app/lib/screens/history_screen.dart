import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/prediction_provider.dart';
import '../models/prediction.dart';
import '../services/api_service.dart';
import '../utils/app_motion.dart';
import '../utils/theme.dart';
import 'prediction_detail_screen.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;
  final TextEditingController _searchController = TextEditingController();
  String _statusFilter = 'all';
  final ApiService _apiService = ApiService();

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _loadHistory();
  }

  void _loadHistory() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      Provider.of<PredictionProvider>(context, listen: false).loadHistory();
    });
  }

  @override
  void dispose() {
    _tabController.dispose();
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Prediction History'),
        bottom: TabBar(
          controller: _tabController,
          indicatorColor: Colors.white,
          tabs: const [
            Tab(text: 'All'),
            Tab(text: 'Disease'),
            Tab(text: 'Compound'),
          ],
        ),
      ),
      body: Consumer<PredictionProvider>(
        builder: (context, provider, _) {
          final visibleList = _applyFilters(provider.history);

          if (provider.history.isEmpty) {
            return const Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    Icons.history,
                    size: 64,
                    color: Colors.grey,
                  ),
                  SizedBox(height: 16),
                  Text(
                    'No predictions yet',
                    style: TextStyle(
                      fontSize: 18,
                      color: Colors.grey,
                    ),
                  ),
                  SizedBox(height: 8),
                  Text(
                    'Start scanning plants to see history',
                    style: TextStyle(color: Colors.grey),
                  ),
                ],
              ),
            );
          }

          return Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 14, 16, 8),
                child: TextField(
                  controller: _searchController,
                  decoration: InputDecoration(
                    hintText: 'Search prediction class...',
                    prefixIcon: const Icon(Icons.search),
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
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
                child: Row(
                  children: [
                    _filterChip('all', 'All'),
                    const SizedBox(width: 8),
                    _filterChip('healthy', 'Healthy'),
                    const SizedBox(width: 8),
                    _filterChip('issues', 'Issues'),
                  ],
                ),
              ),
              Expanded(
                child: TabBarView(
                  controller: _tabController,
                  children: [
                    _buildHistoryList(visibleList),
                    _buildHistoryList(
                      visibleList.where((p) => p.predictionType == 'disease').toList(),
                    ),
                    _buildHistoryList(
                      visibleList.where((p) => p.predictionType == 'compound').toList(),
                    ),
                  ],
                ),
              ),
            ],
          );
        },
      ),
    );
  }

  Widget _buildHistoryList(List<PredictionResult> predictions) {
    if (predictions.isEmpty) {
      return const Center(
        child: Text('No predictions match current filters'),
      );
    }

    return RefreshIndicator(
      onRefresh: () async {
        await Provider.of<PredictionProvider>(context, listen: false).loadHistory();
      },
      child: ListView.builder(
        padding: const EdgeInsets.all(16),
        itemCount: predictions.length,
        itemBuilder: (context, index) {
          final prediction = predictions[index];
          return _buildHistoryCard(prediction);
        },
      ),
    );
  }

  Widget _buildHistoryCard(PredictionResult prediction) {
    final isDisease = prediction.predictionType == 'disease';
    final isHealthy = prediction.predictedClass.toLowerCase() == 'healthy';
    
    Color statusColor;
    IconData statusIcon;
    
    if (isDisease) {
      statusColor = isHealthy ? AppColors.healthy : AppColors.bacterial;
      statusIcon = isHealthy ? Icons.check_circle : Icons.warning;
    } else {
      statusColor = AppColors.fungal;
      statusIcon = Icons.science;
    }

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
          ),
        ],
      ),
      child: ListTile(
        onTap: prediction.id == null
            ? null
            : () {
                Navigator.of(context).push(
                  AppMotion.slideFadeRoute(
                    PredictionDetailScreen(predictionId: prediction.id!),
                  ),
                );
              },
        contentPadding: const EdgeInsets.all(16),
        leading: _buildLeading(prediction, statusColor, statusIcon),
        title: Text(
          prediction.displayName,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const SizedBox(height: 4),
            Text(
              'Confidence: ${prediction.confidencePercentage}',
              style: TextStyle(color: Colors.grey[600], fontSize: 12),
            ),
            const SizedBox(height: 2),
            Text(
              isHealthy ? 'Status: Healthy' : 'Status: Attention needed',
              style: TextStyle(
                color: isHealthy ? AppColors.success : AppColors.warning,
                fontSize: 11,
                fontWeight: FontWeight.w600,
              ),
            ),
            if (prediction.createdAt != null) ...[
              const SizedBox(height: 2),
              Text(
                _formatDate(prediction.createdAt!),
                style: TextStyle(color: Colors.grey[400], fontSize: 11),
              ),
            ],
          ],
        ),
        trailing: Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
          decoration: BoxDecoration(
            color: isDisease ? AppColors.bacterial.withOpacity(0.1) : AppColors.fungal.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Text(
            prediction.predictionType.toUpperCase(),
            style: TextStyle(
              fontSize: 10,
              fontWeight: FontWeight.bold,
              color: isDisease ? AppColors.bacterial : AppColors.fungal,
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildLeading(PredictionResult prediction, Color statusColor, IconData statusIcon) {
    if (prediction.imageFilename != null && prediction.imageFilename!.isNotEmpty) {
      final imageUrl = _apiService.getPredictionImageUrl(prediction.imageFilename!);
      return ClipRRect(
        borderRadius: BorderRadius.circular(10),
        child: Image.network(
          imageUrl,
          width: 48,
          height: 48,
          fit: BoxFit.cover,
          errorBuilder: (_, __, ___) => Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(
              color: statusColor.withOpacity(0.1),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(statusIcon, color: statusColor),
          ),
        ),
      );
    }

    return Container(
      width: 48,
      height: 48,
      decoration: BoxDecoration(
        color: statusColor.withOpacity(0.1),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Icon(statusIcon, color: statusColor),
    );
  }

  Widget _filterChip(String value, String label) {
    final selected = _statusFilter == value;
    return ChoiceChip(
      selected: selected,
      label: Text(label),
      onSelected: (_) => setState(() => _statusFilter = value),
    );
  }

  List<PredictionResult> _applyFilters(List<PredictionResult> list) {
    final query = _searchController.text.trim().toLowerCase();

    return list.where((item) {
      if (query.isNotEmpty) {
        final classMatch = item.predictedClass.toLowerCase().contains(query);
        final typeMatch = item.predictionType.toLowerCase().contains(query);
        if (!classMatch && !typeMatch) {
          return false;
        }
      }

      if (_statusFilter == 'healthy' && item.predictedClass.toLowerCase() != 'healthy') {
        return false;
      }

      if (_statusFilter == 'issues' && item.predictedClass.toLowerCase() == 'healthy') {
        return false;
      }

      return true;
    }).toList();
  }

  String _formatDate(DateTime date) {
    final now = DateTime.now();
    final difference = now.difference(date);

    if (difference.inDays == 0) {
      return 'Today';
    } else if (difference.inDays == 1) {
      return 'Yesterday';
    } else if (difference.inDays < 7) {
      return '${difference.inDays} days ago';
    } else {
      return '${date.day}/${date.month}/${date.year}';
    }
  }
}
