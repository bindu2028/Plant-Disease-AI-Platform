import 'package:flutter/foundation.dart';

import '../models/user.dart';
import '../services/api_service.dart';

enum AuthStatus {
  initial,
  loading,
  authenticated,
  unauthenticated,
  error,
}

class AuthProvider with ChangeNotifier {
  final ApiService _apiService = ApiService();

  AuthStatus _status = AuthStatus.initial;
  User? _user;
  String? _errorMessage;

  AuthStatus get status => _status;
  User? get user => _user;
  String? get errorMessage => _errorMessage;
  bool get isAuthenticated => _status == AuthStatus.authenticated;

  AuthProvider() {
    _apiService.init();
    checkAuthStatus();
  }

  Future<void> checkAuthStatus() async {
    _status = AuthStatus.loading;
    notifyListeners();

    try {
      final hasToken = await _apiService.hasValidToken();
      if (hasToken) {
        _user = await _apiService.getProfile();
        _status = AuthStatus.authenticated;
      } else {
        _status = AuthStatus.unauthenticated;
      }
    } catch (_) {
      _status = AuthStatus.unauthenticated;
    }

    notifyListeners();
  }

  Future<bool> login(String username, String password) async {
    _status = AuthStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await _apiService.login(username, password);
      _user = User.fromJson(response['user']);
      _status = AuthStatus.authenticated;
      notifyListeners();
      return true;
    } catch (error) {
      _status = AuthStatus.error;
      _errorMessage = _parseError(error);
      notifyListeners();
      return false;
    }
  }

  Future<bool> register({
    required String username,
    required String email,
    required String password,
    String? fullName,
  }) async {
    _status = AuthStatus.loading;
    _errorMessage = null;
    notifyListeners();

    try {
      final response = await _apiService.register(
        username: username,
        email: email,
        password: password,
        fullName: fullName,
      );
      _user = User.fromJson(response['user']);
      _status = AuthStatus.authenticated;
      notifyListeners();
      return true;
    } catch (error) {
      _status = AuthStatus.error;
      _errorMessage = _parseError(error);
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    await _apiService.logout();
    _user = null;
    _status = AuthStatus.unauthenticated;
    notifyListeners();
  }

  Future<void> refreshProfile() async {
    try {
      _user = await _apiService.getProfile();
      notifyListeners();
    } catch (_) {
      // Keep existing profile on refresh failures.
    }
  }

  Future<bool> updateProfile({String? email, String? fullName}) async {
    try {
      _user = await _apiService.updateProfile(email: email, fullName: fullName);
      notifyListeners();
      return true;
    } catch (error) {
      _errorMessage = _parseError(error);
      notifyListeners();
      return false;
    }
  }

  Future<bool> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    try {
      await _apiService.changePassword(
        currentPassword: currentPassword,
        newPassword: newPassword,
      );
      return true;
    } catch (error) {
      _errorMessage = _parseError(error);
      notifyListeners();
      return false;
    }
  }

  String _parseError(dynamic error) {
    final errorStr = error.toString();
    
    // Extract message from Exception(message) format
    if (errorStr.contains('Exception:')) {
      return errorStr.replaceAll('Exception: ', '').trim();
    }
    
    final message = errorStr.toLowerCase();
    
    if (message.contains('username already exists')) {
      return 'Username already exists. Please choose a different username.';
    }
    if (message.contains('email already registered')) {
      return 'Email already registered. Please use a different email or log in.';
    }
    if (message.contains('invalid credentials') || message.contains('invalid username or password')) {
      return 'Invalid username or password';
    }
    if (message.contains('socketexception') || message.contains('connection')) {
      return 'Unable to connect to server. Please check your internet connection.';
    }
    if (message.contains('timeout')) {
      return 'Request timed out. Please try again.';
    }
    if (message.contains('password must')) {
      return errorStr; // Show backend password validation messages
    }
    
    return 'An error occurred. Please try again.';
  }

  void clearError() {
    _errorMessage = null;
    if (_status == AuthStatus.error) {
      _status = AuthStatus.unauthenticated;
    }
    notifyListeners();
  }
}
