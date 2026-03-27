class PredictionResult {
  final int? id;
  final String predictionType;
  final String predictedClass;
  final double confidence;
  final Map<String, double>? allPredictions;
  final List<Remedy>? remedies;
  final String? taskId;
  final String status;
  final DateTime? createdAt;

  PredictionResult({
    this.id,
    required this.predictionType,
    required this.predictedClass,
    required this.confidence,
    this.allPredictions,
    this.remedies,
    this.taskId,
    this.status = 'completed',
    this.createdAt,
  });

  factory PredictionResult.fromJson(Map<String, dynamic> json) {
    return PredictionResult(
      id: json['id'],
      predictionType: json['prediction_type'] ?? 'disease',
      predictedClass: json['predicted_class'] ?? json['disease'] ?? '',
      confidence: (json['confidence'] ?? 0.0).toDouble(),
      allPredictions: json['all_predictions'] != null
          ? Map<String, double>.from(
              json['all_predictions'].map((k, v) => MapEntry(k, v.toDouble())))
          : null,
      remedies: json['remedies'] != null
          ? (json['remedies'] as List).map((r) => Remedy.fromJson(r)).toList()
          : null,
      taskId: json['task_id'],
      status: json['status'] ?? 'completed',
      createdAt: json['created_at'] != null
          ? DateTime.parse(json['created_at'])
          : null,
    );
  }

  bool get isHealthy => predictedClass.toLowerCase() == 'healthy';
  
  String get displayName {
    return predictedClass.replaceAll('_', ' ').toUpperCase();
  }
  
  String get confidencePercentage {
    return '${(confidence * 100).toStringAsFixed(1)}%';
  }
}

class Remedy {
  final String name;
  final String description;
  final String application;

  Remedy({
    required this.name,
    required this.description,
    required this.application,
  });

  factory Remedy.fromJson(Map<String, dynamic> json) {
    return Remedy(
      name: json['name'] ?? '',
      description: json['description'] ?? '',
      application: json['application'] ?? '',
    );
  }
}

class CompoundResult {
  final String compoundType;
  final String classification;
  final double confidence;
  final String source;
  final List<String> potentialApplications;

  CompoundResult({
    required this.compoundType,
    required this.classification,
    required this.confidence,
    required this.source,
    required this.potentialApplications,
  });

  factory CompoundResult.fromJson(Map<String, dynamic> json) {
    return CompoundResult(
      compoundType: json['compound_type'] ?? '',
      classification: json['classification'] ?? '',
      confidence: (json['confidence'] ?? 0.0).toDouble(),
      source: json['source'] ?? '',
      potentialApplications: json['potential_applications'] != null
          ? List<String>.from(json['potential_applications'])
          : [],
    );
  }
}
