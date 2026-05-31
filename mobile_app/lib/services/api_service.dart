import 'dart:io';
import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../utils/constants.dart';
import '../models/user.dart';
import '../models/prediction.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal();

  late Dio _dio;
  final FlutterSecureStorage _storage = const FlutterSecureStorage();
  String? _resolvedBaseUrl;

  void init() {
    _dio = Dio(BaseOptions(
      baseUrl: ApiConstants.baseUrl,
      connectTimeout: const Duration(milliseconds: ApiConstants.connectionTimeout),
      receiveTimeout: const Duration(milliseconds: ApiConstants.receiveTimeout),
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    ));

    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await _storage.read(key: AppConstants.accessTokenKey);
        if (token != null) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        return handler.next(options);
      },
      onError: (error, handler) async {
        if (error.response?.statusCode == 401) {
          // Try to refresh token
          final refreshed = await _refreshToken();
          if (refreshed) {
            // Retry the request
            final opts = error.requestOptions;
            final token = await _storage.read(key: AppConstants.accessTokenKey);
            opts.headers['Authorization'] = 'Bearer $token';
            final response = await _dio.fetch(opts);
            return handler.resolve(response);
          }
        }
        return handler.next(error);
      },
    ));
  }

  List<String> _candidateBaseUrls() {
    final candidates = <String>[
      ApiConstants.baseUrl,
      'http://127.0.0.1:5000',
      'http://10.0.2.2:5000',
    ];

    final unique = <String>[];
    for (final value in candidates) {
      if (!unique.contains(value)) {
        unique.add(value);
      }
    }
    return unique;
  }

  Future<void> _ensureServerReachable() async {
    if (_resolvedBaseUrl != null) {
      _dio.options.baseUrl = _resolvedBaseUrl!;
      return;
    }

    final tried = <String>[];
    for (final baseUrl in _candidateBaseUrls()) {
      tried.add(baseUrl);
      final probe = Dio(
        BaseOptions(
          baseUrl: baseUrl,
          connectTimeout: const Duration(seconds: 5),
          receiveTimeout: const Duration(seconds: 5),
          sendTimeout: const Duration(seconds: 5),
          headers: const {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
          },
        ),
      );

      try {
        final response = await probe.get('/health');
        if (response.statusCode == 200) {
          _resolvedBaseUrl = baseUrl;
          _dio.options.baseUrl = baseUrl;
          return;
        }
      } on DioException {
        // Try next candidate.
      }
    }

    throw Exception(
      'Cannot reach backend. Tried: ${tried.join(', ')}. '
      'If using real phone, connect to same Wi-Fi as PC or enable USB reverse and use localhost.',
    );
  }

  String _friendlyDioError(DioException e, String fallback) {
    String? backendMessage;
    if (e.response?.data is Map<String, dynamic>) {
      final data = e.response!.data as Map<String, dynamic>;
      final errorNode = data['error'];
      if (errorNode is String) {
        backendMessage = errorNode;
      } else if (errorNode is Map<String, dynamic>) {
        backendMessage = errorNode['message']?.toString();
      }
    }

    if (backendMessage != null && backendMessage.isNotEmpty) {
      return backendMessage;
    }

    if (e.response?.statusCode == 401) {
      return 'Please log in again before uploading an image.';
    }

    if (e.response?.statusCode == 413) {
      return 'Image is too large. Please choose a smaller image.';
    }

    switch (e.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.sendTimeout:
        return 'Server timeout. Ensure backend is running and your phone is on the same Wi-Fi as ${ApiConstants.baseUrl}.';
      case DioExceptionType.connectionError:
        return 'Network connection failed. Check Wi-Fi and backend URL: ${ApiConstants.baseUrl}.';
      default:
        return e.message ?? fallback;
    }
  }

  Future<bool> _refreshToken() async {
    try {
      final refreshToken = await _storage.read(key: AppConstants.refreshTokenKey);
      if (refreshToken == null) return false;

      final response = await Dio().post(
        '${ApiConstants.baseUrl}${ApiConstants.refresh}',
        options: Options(headers: {'Authorization': 'Bearer $refreshToken'}),
      );

      if (response.statusCode == 200) {
        await _storage.write(
          key: AppConstants.accessTokenKey,
          value: response.data['access_token'],
        );
        return true;
      }
    } catch (e) {
      // Refresh failed
    }
    return false;
  }

  // Auth methods
  Future<Map<String, dynamic>> login(String username, String password) async {
    try {
      await _ensureServerReachable();
      final response = await _dio.post(
        ApiConstants.login,
        data: {'username': username, 'password': password},
      );
      
      if (response.statusCode == 200) {
        await _storage.write(
          key: AppConstants.accessTokenKey,
          value: response.data['access_token'],
        );
        await _storage.write(
          key: AppConstants.refreshTokenKey,
          value: response.data['refresh_token'],
        );
      }
      
      return response.data;
    } on DioException catch (e) {
      final errorMessage = _friendlyDioError(e, 'Login failed');
      throw Exception(errorMessage);
    }
  }

  Future<Map<String, dynamic>> register({
    required String username,
    required String email,
    required String password,
    String? fullName,
  }) async {
    try {
      await _ensureServerReachable();
      final payload = <String, dynamic>{
        'username': username,
        'email': email,
        'password': password,
      };
      if (fullName != null && fullName.trim().isNotEmpty) {
        payload['full_name'] = fullName.trim();
      }

      final response = await _dio.post(
        ApiConstants.register,
        data: payload,
      );
      
      if (response.statusCode == 201) {
        await _storage.write(
          key: AppConstants.accessTokenKey,
          value: response.data['access_token'],
        );
        await _storage.write(
          key: AppConstants.refreshTokenKey,
          value: response.data['refresh_token'],
        );
      }
      
      return response.data;
    } on DioException catch (e) {
      final errorMessage = _friendlyDioError(e, 'Registration failed');
      throw Exception(errorMessage);
    }
  }

  Future<void> logout() async {
    try {
      await _dio.post(ApiConstants.logout);
    } catch (e) {
      // Ignore errors on logout
    }
    await _storage.delete(key: AppConstants.accessTokenKey);
    await _storage.delete(key: AppConstants.refreshTokenKey);
  }

  Future<User> getProfile() async {
    final response = await _dio.get(ApiConstants.profile);
    return User.fromJson(response.data['user']);
  }

  Future<User> updateProfile({String? email, String? fullName}) async {
    final payload = {
      if (email != null) 'email': email,
      if (fullName != null) 'full_name': fullName,
    };

    final response = await _dio.put(ApiConstants.profile, data: payload);
    return User.fromJson(response.data['user']);
  }

  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    await _dio.post(
      ApiConstants.changePassword,
      data: {
        'current_password': currentPassword,
        'new_password': newPassword,
      },
    );
  }

  // Prediction methods
  Future<Map<String, dynamic>> predictDisease(File imageFile, {bool sync = false}) async {
    try {
      await _ensureServerReachable();

      final token = await _storage.read(key: AppConstants.accessTokenKey);
      if (token == null || token.isEmpty) {
        throw Exception('Please log in first to upload and analyze images.');
      }

      final formData = FormData.fromMap({
        'image': await MultipartFile.fromFile(
          imageFile.path,
          filename: imageFile.path.split(RegExp(r'[\\/]')).last,
        ),
      });

      final endpoint = sync ? ApiConstants.predictDiseaseSync : ApiConstants.predictDisease;
      final response = await _dio.post(endpoint, data: formData);
      return response.data;
    } on DioException catch (e) {
      final errorMessage = _friendlyDioError(e, 'Image upload failed');
      throw Exception(errorMessage);
    }
  }

  Future<Map<String, dynamic>> predictCompound(File imageFile) async {
    try {
      await _ensureServerReachable();

      final token = await _storage.read(key: AppConstants.accessTokenKey);
      if (token == null || token.isEmpty) {
        throw Exception('Please log in first to upload and analyze images.');
      }

      final formData = FormData.fromMap({
        'image': await MultipartFile.fromFile(
          imageFile.path,
          filename: imageFile.path.split(RegExp(r'[\\/]')).last,
        ),
      });

      final response = await _dio.post(ApiConstants.predictCompound, data: formData);
      return response.data;
    } on DioException catch (e) {
      final errorMessage = _friendlyDioError(e, 'Image upload failed');
      throw Exception(errorMessage);
    }
  }

  Future<Map<String, dynamic>> predictCompoundBySmiles(String smiles) async {
    try {
      await _ensureServerReachable();

      final token = await _storage.read(key: AppConstants.accessTokenKey);
      if (token == null || token.isEmpty) {
        throw Exception('Please log in first to use compound prediction.');
      }

      final response = await _dio.post(ApiConstants.predictCompound, data: {'smiles': smiles});
      return response.data;
    } on DioException catch (e) {
      final errorMessage = _friendlyDioError(e, 'SMILES prediction failed');
      throw Exception(errorMessage);
    }
  }

  Future<Map<String, dynamic>> getTaskStatus(String taskId) async {
    final response = await _dio.get('${ApiConstants.taskStatus}/$taskId');
    return response.data;
  }

  Future<Map<String, dynamic>> getTaskResult(String taskId) async {
    final response = await _dio.get('${ApiConstants.taskResult}/$taskId');
    return response.data;
  }

  Future<List<PredictionResult>> getPredictionHistory({
    int page = 1,
    int perPage = 10,
    String? type,
  }) async {
    final queryParams = {
      'page': page.toString(),
      'per_page': perPage.toString(),
      if (type != null) 'type': type,
    };

    final response = await _dio.get(
      ApiConstants.predictionHistory,
      queryParameters: queryParams,
    );

    final predictions = (response.data['predictions'] as List)
        .map((p) => PredictionResult.fromJson(p))
        .toList();
    return predictions;
  }

  Future<PredictionResult> getPredictionDetail(String predictionId) async {
    final response = await _dio.get('${ApiConstants.predictionHistory}/$predictionId');
    return PredictionResult.fromJson(response.data['prediction']);
  }

  String getPredictionImageUrl(String imageFilename) {
    return '${ApiConstants.baseUrl}/api/predict/images/$imageFilename';
  }

  Future<bool> hasValidToken() async {
    final token = await _storage.read(key: AppConstants.accessTokenKey);
    return token != null;
  }
}
