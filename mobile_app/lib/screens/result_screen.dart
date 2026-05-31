import 'dart:io';

import 'package:flutter/material.dart';

import '../utils/advanced_effects.dart';
import '../utils/theme.dart';

class ResultScreen extends StatelessWidget {
  final File imageFile;
  final Map<String, dynamic> response;
  final String scanType;
  final String heroTag;

  const ResultScreen({
    super.key,
    required this.imageFile,
    required this.response,
    required this.scanType,
    this.heroTag = 'scan-hero-image',
  });

  @override
  Widget build(BuildContext context) {
    final resultData = _resultMap();
    final name = _extractName(resultData);
    final confidenceText = _extractConfidenceText(resultData);
    final isHealthy = _extractHealthyFlag(resultData, name);
    final isNonLeaf = _isNonLeafResult(resultData, name);
    final accentColor = isHealthy ? AppColors.success : AppColors.primary;
    final topPredictions = _extractTopPredictions(resultData);
    final certainty = _certaintyLevel(topPredictions);
    final certaintyColor = _certaintyColor(certainty);

    return Scaffold(
      extendBodyBehindAppBar: true,
      appBar: AppBar(
        title: const Text('Scan Result'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [Color(0xFFF5FBF6), Color(0xFFFFFFFF)],
          ),
        ),
        child: SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                _ResultHeaderCard(
                  name: name,
                  confidenceText: confidenceText,
                  certainty: certainty,
                  certaintyColor: certaintyColor,
                  accentColor: accentColor,
                  isHealthy: isHealthy,
                  scanType: scanType,
                ),
                if (isNonLeaf) ...[
                  const SizedBox(height: 20),
                  _AnimatedInfoCard(
                    title: 'Image Check',
                    icon: Icons.info_outline_rounded,
                    accentColor: AppColors.warning,
                    child: const Text(
                      'The uploaded image is not a leaf. Please try again with a clear leaf photo.',
                      style: TextStyle(height: 1.5),
                    ),
                  ),
                ],
                const SizedBox(height: 20),
                _HeroImageCard(
                  heroTag: heroTag,
                  imageFile: imageFile,
                ),
                const SizedBox(height: 20),
                if (!isNonLeaf) ...[
                _AnimatedInfoCard(
                  title: 'Disease Details',
                  icon: isHealthy ? Icons.verified_rounded : Icons.warning_amber_rounded,
                  accentColor: accentColor,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _detailRow('Name', name),
                      const SizedBox(height: 10),
                      _detailRow('Confidence', confidenceText),
                      const SizedBox(height: 10),
                      _detailRow('Status', isHealthy ? 'Healthy' : 'Needs Attention'),
                      if (_extractNote(resultData).isNotEmpty) ...[
                        const SizedBox(height: 14),
                        Container(
                          width: double.infinity,
                          padding: const EdgeInsets.all(14),
                          decoration: BoxDecoration(
                            color: accentColor.withValues(alpha: 0.08),
                            borderRadius: BorderRadius.circular(14),
                          ),
                          child: Text(
                            _extractNote(resultData),
                            style: TextStyle(color: Colors.grey[800], height: 1.5),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                ] else ...[
                  _AnimatedInfoCard(
                    title: 'Image Details',
                    icon: Icons.image_search_rounded,
                    accentColor: AppColors.warning,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        _detailRow('Status', 'Not a leaf'),
                        const SizedBox(height: 10),
                        _detailRow('Action', 'Please upload a clear close-up of a leaf and try again'),
                      ],
                    ),
                  ),
                ],
                if (!isNonLeaf && topPredictions.isNotEmpty) ...[
                  const SizedBox(height: 20),
                  _AnimatedInfoCard(
                    title: 'Model Confidence',
                    icon: Icons.analytics_rounded,
                    accentColor: accentColor,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Top Predictions',
                          style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                        ),
                        const SizedBox(height: 12),
                        ...topPredictions.map(
                          (item) => Padding(
                            padding: const EdgeInsets.only(bottom: 16),
                            child: _ConfidenceRow(
                              label: item.label.toUpperCase(),
                              value: item.probability.clamp(0.0, 1.0),
                              accentColor: accentColor,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
                if (!isNonLeaf && _extractTreatment(resultData).isNotEmpty) ...[
                  const SizedBox(height: 20),
                  _AnimatedInfoCard(
                    title: 'Suggested Treatment',
                    icon: Icons.medication_liquid_rounded,
                    accentColor: accentColor,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        ..._extractTreatment(resultData).map(
                          (item) => Padding(
                            padding: const EdgeInsets.only(bottom: 10),
                            child: Row(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Padding(
                                  padding: const EdgeInsets.only(top: 3),
                                  child: Icon(
                                    isHealthy ? Icons.check_circle_rounded : Icons.local_florist_rounded,
                                    size: 18,
                                    color: accentColor,
                                  ),
                                ),
                                const SizedBox(width: 10),
                                Expanded(
                                  child: Text(
                                    item,
                                    style: const TextStyle(height: 1.45),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
                const SizedBox(height: 12),
                GradientButton(
                  label: 'Back to Scan',
                  icon: Icons.arrow_back_rounded,
                  onPressed: () => Navigator.of(context).pop(),
                  elevation: 8.0,
                  height: 56,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Map<String, dynamic> _resultMap() {
    final normalized = Map<String, dynamic>.from(response);
    final nestedResult = normalized['result'];
    if (nestedResult is Map) {
      return Map<String, dynamic>.from(nestedResult);
    }
    return normalized;
  }

  String _extractName(Map<String, dynamic> resultData) {
    final raw = resultData['disease'] ??
        resultData['predicted_class'] ??
        resultData['classification'] ??
        resultData['label'];
    final value = raw?.toString().trim();
    if (value == null || value.isEmpty) {
      return scanType == 'compound' ? 'Compound Identified' : 'Plant Condition Detected';
    }
    return value;
  }

  String _extractConfidenceText(Map<String, dynamic> resultData) {
    final raw = resultData['confidence'] ?? resultData['confidence_score'] ?? resultData['probability'];
    final parsed = double.tryParse(raw?.toString() ?? '');
    if (parsed == null) {
      return 'Unknown';
    }
    final normalized = parsed > 1 ? parsed / 100 : parsed;
    return '${(normalized * 100).toStringAsFixed(1)}%';
  }

  bool _extractHealthyFlag(Map<String, dynamic> resultData, String name) {
    final isHealthy = resultData['is_healthy'];
    if (isHealthy is bool) return isHealthy;

    final status = resultData['status'] ?? resultData['health'] ?? resultData['label'] ?? resultData['category'];
    final value = status?.toString().toLowerCase() ?? name.toLowerCase();
    return value.contains('healthy') || value.contains('good') || value.contains('normal');
  }

  String _extractNote(Map<String, dynamic> resultData) {
    final note = resultData['note'] ?? resultData['message'] ?? resultData['summary'];
    return note?.toString().trim() ?? '';
  }

  bool _isNonLeafResult(Map<String, dynamic> resultData, String name) {
    final status = (resultData['status'] ?? resultData['category'] ?? '').toString().toLowerCase();
    final note = _extractNote(resultData).toLowerCase();
    final combined = '$status $name ${note.toLowerCase()}';

    return combined.contains('not a leaf') ||
        combined.contains('does not appear to be a plant leaf') ||
        combined.contains('does not appear to be a plant image') ||
        resultData['is_leaf'] == false;
  }

  List<_PredictionItem> _extractTopPredictions(Map<String, dynamic> resultData) {
    final raw = resultData['all_predictions'];
    if (raw == null) return const [];

    final List<_PredictionItem> items = [];

    if (raw is Map) {
      for (final entry in raw.entries) {
        final label = entry.key.toString();
        final probability = double.tryParse(entry.value.toString()) ?? 0;
        items.add(_PredictionItem(label: label, probability: probability));
      }
    } else if (raw is List) {
      items.addAll(
        raw.whereType<Map>().map((entry) {
          final map = Map<String, dynamic>.from(entry);
          final label = (map['label'] ?? map['name'] ?? map['class'] ?? '').toString();
          final probability =
              double.tryParse((map['probability'] ?? map['score'] ?? map['confidence'] ?? 0).toString()) ?? 0;
          return _PredictionItem(label: label.isEmpty ? 'Unknown' : label, probability: probability);
        }),
      );
    } else {
      return const [];
    }

    items.sort((a, b) => b.probability.compareTo(a.probability));
    return items.take(3).toList();
  }

  String _certaintyLevel(List<_PredictionItem> items) {
    if (items.isEmpty) return 'Moderate';
    final top = items.first.probability;
    if (top >= 0.85) return 'High';
    if (top >= 0.6) return 'Moderate';
    return 'Low';
  }

  Color _certaintyColor(String certainty) {
    switch (certainty) {
      case 'High':
        return AppColors.success;
      case 'Low':
        return AppColors.warning;
      default:
        return AppColors.primary;
    }
  }

  List<String> _extractTreatment(Map<String, dynamic> resultData) {
    final raw = resultData['treatment'] ?? resultData['recommended_treatment'] ?? resultData['remedy'];
    if (raw is List) {
      return raw.map((item) => item.toString()).toList();
    }
    if (raw is String && raw.trim().isNotEmpty) {
      return [raw.trim()];
    }
    return const [];
  }

  Widget _detailRow(String label, String value) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SizedBox(
          width: 110,
          child: Text(
            label,
            style: TextStyle(
              color: Colors.grey[700],
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
        Expanded(
          child: Text(
            value,
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
        ),
      ],
    );
  }
}

class _PredictionItem {
  final String label;
  final double probability;

  const _PredictionItem({required this.label, required this.probability});
}

class _ResultHeaderCard extends StatelessWidget {
  final String name;
  final String confidenceText;
  final String certainty;
  final Color certaintyColor;
  final Color accentColor;
  final bool isHealthy;
  final String scanType;

  const _ResultHeaderCard({
    required this.name,
    required this.confidenceText,
    required this.certainty,
    required this.certaintyColor,
    required this.accentColor,
    required this.isHealthy,
    required this.scanType,
  });

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: const Duration(milliseconds: 700),
      curve: Curves.easeOutCubic,
      builder: (context, value, child) {
        return Opacity(
          opacity: value,
          child: Transform.translate(
            offset: Offset(0, 14 * (1 - value)),
            child: Transform.scale(
              scale: 0.96 + (0.04 * value),
              child: child,
            ),
          ),
        );
      },
      child: Card(
        elevation: 0,
        child: Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(18),
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [accentColor.withOpacity(0.12), Colors.white],
            ),
          ),
          child: Row(
            children: [
              _AnimatedStatusIcon(isHealthy: isHealthy, accentColor: accentColor),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      scanType == 'compound' ? 'Compound Result' : 'Disease Result',
                      style: TextStyle(color: Colors.grey[700], fontWeight: FontWeight.w600),
                    ),
                    const SizedBox(height: 6),
                    TweenAnimationBuilder<double>(
                      tween: Tween(begin: 0, end: 1),
                      duration: const Duration(milliseconds: 800),
                      curve: Curves.easeOutBack,
                      builder: (context, value, child) {
                        final safeOpacity = value.clamp(0.0, 1.0).toDouble();
                        return Opacity(
                          opacity: safeOpacity,
                          child: Transform.scale(scale: 0.9 + (0.1 * value), child: child),
                        );
                      },
                      child: Text(
                        name,
                        style: TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.w800,
                          color: accentColor,
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'Confidence: $confidenceText',
                      style: TextStyle(color: Colors.grey[700], fontSize: 15),
                    ),
                    const SizedBox(height: 10),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                      decoration: BoxDecoration(
                        color: certaintyColor.withOpacity(0.12),
                        borderRadius: BorderRadius.circular(999),
                        border: Border.all(color: certaintyColor.withOpacity(0.35)),
                      ),
                      child: Text(
                        '$certainty Certainty',
                        style: TextStyle(
                          color: certaintyColor,
                          fontWeight: FontWeight.w700,
                          fontSize: 12,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _HeroImageCard extends StatelessWidget {
  final String heroTag;
  final File imageFile;

  const _HeroImageCard({required this.heroTag, required this.imageFile});

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: const Duration(milliseconds: 650),
      curve: Curves.easeOutCubic,
      builder: (context, value, child) {
        return Opacity(
          opacity: value,
          child: Transform.translate(
            offset: Offset(0, 16 * (1 - value)),
            child: child,
          ),
        );
      },
      child: Card(
        elevation: 0,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 12),
              child: Row(
                children: [
                  const Expanded(
                    child: Text(
                      'Uploaded Image',
                      style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                    ),
                  ),
                  _AnimatedBadge(
                    icon: Icons.image_rounded,
                    text: 'Matched with AI',
                  ),
                ],
              ),
            ),
            Hero(
              tag: heroTag,
              child: ClipRRect(
                borderRadius: const BorderRadius.vertical(bottom: Radius.circular(18)),
                child: Image.file(
                  imageFile,
                  height: 260,
                  width: double.infinity,
                  fit: BoxFit.cover,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _AnimatedInfoCard extends StatelessWidget {
  final String title;
  final IconData icon;
  final Color accentColor;
  final Widget child;

  const _AnimatedInfoCard({
    required this.title,
    required this.icon,
    required this.accentColor,
    required this.child,
  });

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: const Duration(milliseconds: 720),
      curve: Curves.easeOutCubic,
      builder: (context, value, childWidget) {
        return Opacity(
          opacity: value,
          child: Transform.translate(
            offset: Offset(0, 16 * (1 - value)),
            child: childWidget,
          ),
        );
      },
      child: Card(
        elevation: 0,
        child: Padding(
          padding: const EdgeInsets.all(18),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    width: 42,
                    height: 42,
                    decoration: BoxDecoration(
                      color: accentColor.withOpacity(0.12),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Icon(icon, color: accentColor),
                  ),
                  const SizedBox(width: 12),
                  Text(
                    title,
                    style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              child,
            ],
          ),
        ),
      ),
    );
  }
}

class _ConfidenceRow extends StatelessWidget {
  final String label;
  final double value;
  final Color accentColor;

  const _ConfidenceRow({required this.label, required this.value, required this.accentColor});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Expanded(
              child: Text(
                label,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
            Text(
              '${(value * 100).toStringAsFixed(1)}%',
              style: TextStyle(color: Colors.grey[700], fontWeight: FontWeight.w600),
            ),
          ],
        ),
        const SizedBox(height: 8),
        TweenAnimationBuilder<double>(
          tween: Tween(begin: 0, end: value),
          duration: const Duration(milliseconds: 900),
          curve: Curves.easeOutCubic,
          builder: (context, animatedValue, _) {
            return ClipRRect(
              borderRadius: BorderRadius.circular(999),
              child: LinearProgressIndicator(
                value: animatedValue,
                minHeight: 10,
                backgroundColor: Colors.grey[300],
                valueColor: AlwaysStoppedAnimation<Color>(accentColor),
              ),
            );
          },
        ),
      ],
    );
  }
}

class _AnimatedBadge extends StatelessWidget {
  final IconData icon;
  final String text;

  const _AnimatedBadge({required this.icon, required this.text});

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0.96, end: 1),
      duration: const Duration(milliseconds: 700),
      curve: Curves.easeOutBack,
      builder: (context, value, child) {
        return Transform.scale(scale: value, child: child);
      },
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 7),
        decoration: BoxDecoration(
          color: AppColors.primary.withOpacity(0.08),
          borderRadius: BorderRadius.circular(999),
        ),
        child: Row(
          children: [
            Icon(icon, size: 14, color: AppColors.primary),
            const SizedBox(width: 6),
            Text(
              text,
              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w700),
            ),
          ],
        ),
      ),
    );
  }
}

class _AnimatedStatusIcon extends StatelessWidget {
  final bool isHealthy;
  final Color accentColor;

  const _AnimatedStatusIcon({required this.isHealthy, required this.accentColor});

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0.85, end: 1),
      duration: const Duration(milliseconds: 700),
      curve: Curves.easeOutBack,
      builder: (context, value, child) {
        return Transform.scale(
          scale: value,
          child: child,
        );
      },
      child: Container(
        width: 64,
        height: 64,
        decoration: BoxDecoration(
          color: accentColor.withOpacity(0.12),
          borderRadius: BorderRadius.circular(18),
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            AnimatedOpacity(
              opacity: isHealthy ? 1 : 0,
              duration: const Duration(milliseconds: 300),
              child: Icon(Icons.check_circle_rounded, color: accentColor, size: 34),
            ),
            AnimatedOpacity(
              opacity: isHealthy ? 0 : 1,
              duration: const Duration(milliseconds: 300),
              child: Icon(Icons.warning_amber_rounded, color: accentColor, size: 34),
            ),
          ],
        ),
      ),
    );
  }
}