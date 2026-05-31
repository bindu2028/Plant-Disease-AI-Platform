import 'package:flutter/material.dart';

import '../models/prediction.dart';
import '../services/api_service.dart';
import '../utils/theme.dart';

class PredictionDetailScreen extends StatefulWidget {
  final String predictionId;

  const PredictionDetailScreen({
    super.key,
    required this.predictionId,
  });

  @override
  State<PredictionDetailScreen> createState() => _PredictionDetailScreenState();
}

class _PredictionDetailScreenState extends State<PredictionDetailScreen> {
  final ApiService _apiService = ApiService();

  PredictionResult? _prediction;
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final detail = await _apiService.getPredictionDetail(widget.predictionId);
      setState(() => _prediction = detail);
    } catch (e) {
      setState(() => _error = 'Failed to load prediction details');
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Prediction Detail')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!))
              : _prediction == null
                  ? const Center(child: Text('No prediction data found'))
                  : RefreshIndicator(
                      onRefresh: _load,
                      child: ListView(
                        padding: const EdgeInsets.all(16),
                        children: [
                          _imageCard(_prediction!),
                          const SizedBox(height: 14),
                          _resultHeader(_prediction!),
                          const SizedBox(height: 14),
                          if (_prediction!.allPredictions != null &&
                              _prediction!.allPredictions!.isNotEmpty)
                            _probabilityCard(_prediction!),
                          if (_prediction!.treatment.isNotEmpty) ...[
                            const SizedBox(height: 14),
                            _treatmentCard(_prediction!),
                          ],
                          if (_prediction!.note.isNotEmpty) ...[
                            const SizedBox(height: 14),
                            _noteCard(_prediction!.note),
                          ],
                        ],
                      ),
                    ),
    );
  }

  Widget _imageCard(PredictionResult prediction) {
    if (prediction.imageFilename == null || prediction.imageFilename!.isEmpty) {
      return const SizedBox.shrink();
    }

    final imageUrl = _apiService.getPredictionImageUrl(prediction.imageFilename!);
    return Container(
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(14),
        color: Colors.white,
      ),
      child: AspectRatio(
        aspectRatio: 16 / 10,
        child: Image.network(
          imageUrl,
          fit: BoxFit.cover,
          errorBuilder: (_, __, ___) => const Center(child: Text('Image unavailable')),
        ),
      ),
    );
  }

  Widget _resultHeader(PredictionResult prediction) {
    final bool healthy = prediction.isHealthy;
    final Color color = healthy ? AppColors.success : AppColors.warning;

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            prediction.displayName,
            style: TextStyle(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
          const SizedBox(height: 8),
          Text('Confidence: ${prediction.confidencePercentage}'),
          const SizedBox(height: 4),
          Text('Severity: ${prediction.severity.toUpperCase()}'),
          if (prediction.createdAt != null) ...[
            const SizedBox(height: 4),
            Text('Created: ${prediction.createdAt}'),
          ],
        ],
      ),
    );
  }

  Widget _probabilityCard(PredictionResult prediction) {
    final sorted = prediction.allPredictions!.entries.toList()
      ..sort((a, b) => b.value.compareTo(a.value));

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Detection Breakdown',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 12),
          ...sorted.map((entry) {
            return Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(entry.key.toUpperCase()),
                      Text('${(entry.value * 100).toStringAsFixed(1)}%'),
                    ],
                  ),
                  const SizedBox(height: 5),
                  LinearProgressIndicator(value: entry.value),
                ],
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _treatmentCard(PredictionResult prediction) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Recommended Treatment',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 10),
          ...prediction.treatment.map((item) {
            return Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('• '),
                  Expanded(child: Text(item)),
                ],
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _noteCard(String note) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Note',
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 8),
          Text(note),
        ],
      ),
    );
  }
}
