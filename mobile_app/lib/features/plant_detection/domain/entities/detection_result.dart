class DetectionResult {
  final String diseaseName;
  final double confidence;
  final String recommendation;

  const DetectionResult({
    required this.diseaseName,
    required this.confidence,
    required this.recommendation,
  });
}
