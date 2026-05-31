import 'dart:convert';

import 'package:http/http.dart' as http;

import '../../../../../utils/constants.dart';
import '../../domain/entities/detection_result.dart';
import '../../domain/repositories/detection_repository.dart';

class ApiDetectionRepository implements DetectionRepository {
  final Uri endpoint;

  ApiDetectionRepository({
    Uri? endpoint,
  }) : endpoint = endpoint ??
            Uri.parse('${ApiConstants.baseUrl}${ApiConstants.predictDiseaseSync}');

  @override
  Future<DetectionResult> detectDisease(String imagePath) async {
    try {
      final request = http.MultipartRequest('POST', endpoint)
        ..files.add(await http.MultipartFile.fromPath('image', imagePath));

      final streamed = await request.send();
      final body = await streamed.stream.bytesToString();

      if (streamed.statusCode < 200 || streamed.statusCode >= 300) {
        throw Exception('Server error (${streamed.statusCode}). Please try again.');
      }

      final Map<String, dynamic> data = jsonDecode(body) as Map<String, dynamic>;

      final predictionName = (data['prediction'] ?? data['result'] ?? data['disease'] ?? 'Unknown').toString();
      final confidenceRaw = data['confidence'] ?? data['score'] ?? 0.0;
      final confidence = (confidenceRaw is num ? confidenceRaw : 0.0).toDouble();
      final recommendation =
          (data['recommendation'] ?? data['message'] ?? 'No recommendation provided.').toString();

      return DetectionResult(
        diseaseName: predictionName,
        confidence: confidence,
        recommendation: recommendation,
      );
    } on FormatException {
      throw Exception('Invalid response format from server.');
    } on http.ClientException {
      throw Exception('Could not reach server. Check API URL and network connection.');
    }
  }
}
