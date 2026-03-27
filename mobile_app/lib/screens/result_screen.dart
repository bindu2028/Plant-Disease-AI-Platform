import 'dart:io';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/prediction_provider.dart';
import '../models/prediction.dart';
import '../utils/theme.dart';

class ResultScreen extends StatelessWidget {
  final String scanType;
  final File imageFile;

  const ResultScreen({
    super.key,
    required this.scanType,
    required this.imageFile,
  });

  @override
  Widget build(BuildContext context) {
    final provider = Provider.of<PredictionProvider>(context);

    return Scaffold(
      appBar: AppBar(
        title: Text(scanType == 'disease' ? 'Disease Result' : 'Compound Result'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Image preview
            ClipRRect(
              borderRadius: BorderRadius.circular(16),
              child: Image.file(
                imageFile,
                height: 200,
                width: double.infinity,
                fit: BoxFit.cover,
              ),
            ),
            const SizedBox(height: 24),

            if (scanType == 'disease' && provider.currentPrediction != null)
              _buildDiseaseResult(provider.currentPrediction!)
            else if (scanType == 'compound' && provider.currentCompound != null)
              _buildCompoundResult(provider.currentCompound!)
            else
              const Center(child: Text('No result available')),
          ],
        ),
      ),
    );
  }

  Widget _buildDiseaseResult(PredictionResult prediction) {
    final isHealthy = prediction.isHealthy;
    final statusColor = isHealthy ? AppColors.healthy : AppColors.bacterial;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        // Main result card
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            color: statusColor.withOpacity(0.1),
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: statusColor.withOpacity(0.3)),
          ),
          child: Column(
            children: [
              Icon(
                isHealthy ? Icons.check_circle : Icons.warning,
                size: 64,
                color: statusColor,
              ),
              const SizedBox(height: 16),
              Text(
                prediction.displayName,
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: statusColor,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'Confidence: ${prediction.confidencePercentage}',
                style: TextStyle(
                  fontSize: 16,
                  color: Colors.grey[600],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 24),

        // All predictions
        if (prediction.allPredictions != null) ...[
          const Text(
            'All Predictions',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 12),
          ...prediction.allPredictions!.entries.map((entry) {
            final percentage = (entry.value * 100);
            return Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        entry.key.toUpperCase(),
                        style: const TextStyle(fontWeight: FontWeight.w500),
                      ),
                      Text('${percentage.toStringAsFixed(1)}%'),
                    ],
                  ),
                  const SizedBox(height: 4),
                  LinearProgressIndicator(
                    value: entry.value,
                    backgroundColor: Colors.grey[200],
                    valueColor: AlwaysStoppedAnimation<Color>(
                      entry.key == prediction.predictedClass
                          ? statusColor
                          : Colors.grey,
                    ),
                  ),
                ],
              ),
            );
          }),
        ],
        const SizedBox(height: 24),

        // Remedies
        if (!isHealthy && prediction.remedies != null && prediction.remedies!.isNotEmpty) ...[
          const Text(
            'Recommended Remedies',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 12),
          ...prediction.remedies!.map((remedy) => _buildRemedyCard(remedy)),
        ],
      ],
    );
  }

  Widget _buildRemedyCard(Remedy remedy) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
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
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: AppColors.success.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: const Icon(
                  Icons.healing,
                  color: AppColors.success,
                  size: 20,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  remedy.name,
                  style: const TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(
            remedy.description,
            style: TextStyle(color: Colors.grey[700]),
          ),
          const SizedBox(height: 8),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.grey[100],
              borderRadius: BorderRadius.circular(8),
            ),
            child: Row(
              children: [
                const Icon(Icons.info_outline, size: 18, color: AppColors.primary),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    remedy.application,
                    style: const TextStyle(
                      fontSize: 13,
                      color: AppColors.textSecondary,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCompoundResult(CompoundResult compound) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            color: AppColors.fungal.withOpacity(0.1),
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: AppColors.fungal.withOpacity(0.3)),
          ),
          child: Column(
            children: [
              const Icon(
                Icons.science,
                size: 64,
                color: AppColors.fungal,
              ),
              const SizedBox(height: 16),
              Text(
                compound.classification.toUpperCase(),
                style: const TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: AppColors.fungal,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'Confidence: ${(compound.confidence * 100).toStringAsFixed(1)}%',
                style: TextStyle(
                  fontSize: 16,
                  color: Colors.grey[600],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 24),

        // Details
        _buildDetailCard('Compound Type', compound.compoundType),
        _buildDetailCard('Source', compound.source),
        const SizedBox(height: 16),

        // Applications
        if (compound.potentialApplications.isNotEmpty) ...[
          const Text(
            'Potential Applications',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: compound.potentialApplications.map((app) {
              return Chip(
                label: Text(app),
                backgroundColor: AppColors.fungal.withOpacity(0.1),
                labelStyle: const TextStyle(color: AppColors.fungal),
              );
            }).toList(),
          ),
        ],
      ],
    );
  }

  Widget _buildDetailCard(String label, String value) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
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
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            label,
            style: TextStyle(color: Colors.grey[600]),
          ),
          Text(
            value.toUpperCase(),
            style: const TextStyle(fontWeight: FontWeight.bold),
          ),
        ],
      ),
    );
  }
}
