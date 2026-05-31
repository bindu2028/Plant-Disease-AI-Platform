import 'dart:io';

import '../../domain/entities/detection_result.dart';
import '../../domain/usecases/detect_disease_usecase.dart';

class DetectionViewModel {
  final DetectDiseaseUseCase detectDiseaseUseCase;

  DetectionViewModel({required this.detectDiseaseUseCase});

  Future<DetectionResult> detect(File imageFile) async {
    return detectDiseaseUseCase(imageFile.path);
  }
}
