class ApiConstants {
  // Override using: flutter run --dart-define=API_BASE_URL=http://192.168.1.3:5000
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://192.168.1.3:5000',
  );
  
  // Auth endpoints
  static const String login = '/api/auth/login';
  static const String register = '/api/auth/register';
  static const String refresh = '/api/auth/refresh';
  static const String logout = '/api/auth/logout';
  static const String profile = '/api/auth/me';
  static const String changePassword = '/api/auth/change-password';
  
  // Prediction endpoints
  static const String predictDisease = '/api/predict/disease';
  static const String predictDiseaseSync = '/api/predict/disease/sync';
  static const String predictCompound = '/api/predict/compound';
  static const String predictionHistory = '/api/predict/history';
  
  // Task endpoints
  static const String taskStatus = '/api/tasks/status';
  static const String taskResult = '/api/tasks/result';
  
  // Timeouts
  static const int connectionTimeout = 30000;
  static const int receiveTimeout = 30000;
}

class AppConstants {
  static const String appName = 'Plant Disease Detection';
  static const String appVersion = '1.0.0';
  
  // Storage keys
  static const String accessTokenKey = 'access_token';
  static const String refreshTokenKey = 'refresh_token';
  static const String userKey = 'user_data';
  
  // Image settings
  static const int maxImageSize = 1024;
  static const double imageQuality = 0.8;
}
