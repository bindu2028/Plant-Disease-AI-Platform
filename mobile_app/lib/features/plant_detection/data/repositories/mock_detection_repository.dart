import '../../domain/entities/detection_result.dart';
import '../../domain/repositories/detection_repository.dart';

class MockDetectionRepository implements DetectionRepository {
  @override
  Future<DetectionResult> detectDisease(String imagePath) async {
    await Future.delayed(const Duration(seconds: 1));

    final normalized = imagePath.toLowerCase();
    if (normalized.contains('healthy')) {
      return const DetectionResult(
        diseaseName: 'Healthy Leaf',
        confidence: 0.96,
        recommendation: 'No disease detected. Continue normal care.',
      );
    }

    if (normalized.contains('rust')) {
      return const DetectionResult(
        diseaseName: 'Leaf Rust',
        confidence: 0.89,
        recommendation: 'Remove infected leaves and apply fungicide weekly.',
      );
    }

    return const DetectionResult(
      diseaseName: 'Early Blight',
      confidence: 0.83,
      recommendation: 'Improve airflow and use a preventive copper spray.',
    );
  }
}
