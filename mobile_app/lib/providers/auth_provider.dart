import 'package:flutter/foundation.dart';import 'package:flutter/foundation.dart';
































































































































}  }    notifyListeners();    }      _status = AuthStatus.unauthenticated;    if (_status == AuthStatus.error) {    _errorMessage = null;  void clearError() {  }    return 'An error occurred. Please try again.';    }      return 'Unable to connect to server';    } else if (error.toString().contains('SocketException')) {      return 'Username or email already exists';    } else if (error.toString().contains('already exists')) {      return 'Invalid username or password';    if (error.toString().contains('Invalid credentials')) {  String _parseError(dynamic error) {  }    }      // Handle error silently    } catch (e) {      notifyListeners();      _user = await _apiService.getProfile();    try {  Future<void> refreshProfile() async {  }    notifyListeners();    _status = AuthStatus.unauthenticated;    _user = null;    await _apiService.logout();  Future<void> logout() async {  }    }      return false;      notifyListeners();      _errorMessage = _parseError(e);      _status = AuthStatus.error;    } catch (e) {      return true;      notifyListeners();      _status = AuthStatus.authenticated;      _user = User.fromJson(response['user']);            );        fullName: fullName,        password: password,        email: email,        username: username,      final response = await _apiService.register(      notifyListeners();      _errorMessage = null;      _status = AuthStatus.loading;    try {  }) async {    String? fullName,    required String password,    required String email,    required String username,  Future<bool> register({  }    }      return false;      notifyListeners();      _errorMessage = _parseError(e);      _status = AuthStatus.error;    } catch (e) {      return true;      notifyListeners();      _status = AuthStatus.authenticated;      _user = User.fromJson(response['user']);      final response = await _apiService.login(username, password);      notifyListeners();      _errorMessage = null;      _status = AuthStatus.loading;    try {  Future<bool> login(String username, String password) async {  }    notifyListeners();    }      _status = AuthStatus.unauthenticated;    } catch (e) {      }        _status = AuthStatus.unauthenticated;      } else {        _status = AuthStatus.authenticated;        _user = await _apiService.getProfile();      if (hasToken) {      final hasToken = await _apiService.hasValidToken();    try {  Future<void> checkAuthStatus() async {  }    checkAuthStatus();    _apiService.init();  AuthProvider() {  bool get isAuthenticated => _status == AuthStatus.authenticated;  String? get errorMessage => _errorMessage;  User? get user => _user;  AuthStatus get status => _status;  String? _errorMessage;  User? _user;  AuthStatus _status = AuthStatus.initial;    final ApiService _apiService = ApiService();class AuthProvider with ChangeNotifier {}  error,  unauthenticated,  authenticated,  loading,  initial,enum AuthStatus {import '../services/api_service.dart';import '../models/user.dart';import '../models/user.dart';
import '../services/api_service.dart';

enum AuthStatus { initial, loading, authenticated, unauthenticated, error }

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
    _checkAuthStatus();
  }

  Future<void> _checkAuthStatus() async {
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
    } catch (e) {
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
    } catch (e) {
      _status = AuthStatus.error;
      _errorMessage = _parseError(e);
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
    } catch (e) {
      _status = AuthStatus.error;
      _errorMessage = _parseError(e);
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
    } catch (e) {
      // Handle error
    }
  }

  String _parseError(dynamic error) {
    if (error.toString().contains('error')) {
      try {
        return error.response?.data['error'] ?? 'An error occurred';
      } catch (e) {
        return 'An error occurred';
      }
    }
    return 'Connection error. Please try again.';
  }

  void clearError() {
    _errorMessage = null;
    if (_status == AuthStatus.error) {
      _status = AuthStatus.unauthenticated;
    }
    notifyListeners();
  }
}
