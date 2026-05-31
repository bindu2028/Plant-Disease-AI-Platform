import '../entities/detection_result.dart';
import '../repositories/detection_repository.dart';

class DetectDiseaseUseCase {
  final DetectionRepository repository;

  DetectDiseaseUseCase(this.repository);

  Future<DetectionResult> call(String imagePath) {
    return repository.detectDisease(imagePath);
  }
}
