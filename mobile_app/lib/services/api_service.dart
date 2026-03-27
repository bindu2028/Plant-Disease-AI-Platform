import 'dart:convert';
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
  }

  Future<Map<String, dynamic>> register({
    required String username,
    required String email,
    required String password,
    String? fullName,
  }) async {
    final response = await _dio.post(
      ApiConstants.register,
      data: {
        'username': username,
        'email': email,
        'password': password,
        'full_name': fullName,
      },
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

  // Prediction methods
  Future<Map<String, dynamic>> predictDisease(File imageFile, {bool sync = false}) async {
    final formData = FormData.fromMap({
      'image': await MultipartFile.fromFile(
        imageFile.path,
        filename: imageFile.path.split('/').last,
      ),
    });

    final endpoint = sync ? ApiConstants.predictDiseaseSync : ApiConstants.predictDisease;
    final response = await _dio.post(endpoint, data: formData);
    return response.data;
  }

  Future<Map<String, dynamic>> predictCompound(File imageFile) async {
    final formData = FormData.fromMap({
      'image': await MultipartFile.fromFile(
        imageFile.path,
        filename: imageFile.path.split('/').last,
      ),
    });

    final response = await _dio.post(ApiConstants.predictCompound, data: formData);
    return response.data;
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

  Future<bool> hasValidToken() async {
    final token = await _storage.read(key: AppConstants.accessTokenKey);
    return token != null;
  }
}
