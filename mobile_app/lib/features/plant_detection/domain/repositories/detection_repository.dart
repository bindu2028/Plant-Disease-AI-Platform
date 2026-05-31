import '../entities/detection_result.dart';

abstract class DetectionRepository {
  Future<DetectionResult> detectDisease(String imagePath);
}
