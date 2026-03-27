import 'dart:async';
import 'dart:io';
import 'package:flutter/foundation.dart';
import '../models/prediction.dart';
import '../services/api_service.dart';

enum PredictionStatus {
  initial,
  loading,
  polling,
  success,
  error,
}

class PredictionProvider with ChangeNotifier {
  final ApiService _apiService = ApiService();
  
  PredictionStatus _status = PredictionStatus.initial;
  PredictionResult? _currentPrediction;
  CompoundResult? _currentCompound;
  List<PredictionResult> _history = [];
  String? _errorMessage;
  String? _currentTaskId;
  Timer? _pollingTimer;

  PredictionStatus get status => _status;
  PredictionResult? get currentPrediction => _currentPrediction;
  CompoundResult? get currentCompound => _currentCompound;
  List<PredictionResult> get history => _history;
  String? get errorMessage => _errorMessage;
  bool get isLoading => _status == PredictionStatus.loading || _status == PredictionStatus.polling;

  Future<void> predictDisease(File imageFile, {bool async = true}) async {
    try {
      _status = PredictionStatus.loading;
      _errorMessage = null;
      _currentPrediction = null;
      notifyListeners();

      final response = await _apiService.predictDisease(imageFile, sync: !async);

      if (async && response['task_id'] != null) {
        _currentTaskId = response['task_id'];
        _status = PredictionStatus.polling;
        notifyListeners();
        _startPolling();
      } else {
        _currentPrediction = PredictionResult.fromJson(response['result'] ?? response);
        _status = PredictionStatus.success;
        notifyListeners();
      }
    } catch (e) {
      _status = PredictionStatus.error;
      _errorMessage = e.toString();
      notifyListeners();
    }
  }

  Future<void> predictCompound(File imageFile) async {
    try {
      _status = PredictionStatus.loading;
      _errorMessage = null;
      _currentCompound = null;
      notifyListeners();

      final response = await _apiService.predictCompound(imageFile);

      if (response['task_id'] != null) {
        _currentTaskId = response['task_id'];
        _status = PredictionStatus.polling;
        notifyListeners();
        _startPollingCompound();
      } else {
        _currentCompound = CompoundResult.fromJson(response['result'] ?? response);
        _status = PredictionStatus.success;
        notifyListeners();
      }
    } catch (e) {
      _status = PredictionStatus.error;
      _errorMessage = e.toString();
      notifyListeners();
    }
  }

  void _startPolling() {
    _pollingTimer?.cancel();
    _pollingTimer = Timer.periodic(const Duration(seconds: 2), (timer) async {
      if (_currentTaskId == null) {
        timer.cancel();
        return;
      }

      try {
        final response = await _apiService.getTaskStatus(_currentTaskId!);
        
        if (response['status'] == 'SUCCESS') {
          timer.cancel();
          final result = response['result'];
          _currentPrediction = PredictionResult.fromJson(result['result'] ?? result);
          _status = PredictionStatus.success;
          notifyListeners();
        } else if (response['status'] == 'FAILURE') {
          timer.cancel();
          _status = PredictionStatus.error;
          _errorMessage = response['error'] ?? 'Prediction failed';
          notifyListeners();
        }
      } catch (e) {
        timer.cancel();
        _status = PredictionStatus.error;
        _errorMessage = e.toString();
        notifyListeners();
      }
    });
  }

  void _startPollingCompound() {
    _pollingTimer?.cancel();
    _pollingTimer = Timer.periodic(const Duration(seconds: 2), (timer) async {
      if (_currentTaskId == null) {
        timer.cancel();
        return;
      }

      try {
        final response = await _apiService.getTaskStatus(_currentTaskId!);
        
        if (response['status'] == 'SUCCESS') {
          timer.cancel();
          final result = response['result'];
          _currentCompound = CompoundResult.fromJson(result['result'] ?? result);
          _status = PredictionStatus.success;
          notifyListeners();
        } else if (response['status'] == 'FAILURE') {
          timer.cancel();
          _status = PredictionStatus.error;
          _errorMessage = response['error'] ?? 'Classification failed';
          notifyListeners();
        }
      } catch (e) {
        timer.cancel();
        _status = PredictionStatus.error;
        _errorMessage = e.toString();
        notifyListeners();
      }
    });
  }

  Future<void> loadHistory({String? type}) async {
    try {
      _history = await _apiService.getPredictionHistory(type: type);
      notifyListeners();
    } catch (e) {
      // Handle silently
    }
  }

  void reset() {
    _pollingTimer?.cancel();
    _status = PredictionStatus.initial;
    _currentPrediction = null;
    _currentCompound = null;
    _currentTaskId = null;
    _errorMessage = null;
    notifyListeners();
  }

  @override
  void dispose() {
    _pollingTimer?.cancel();
    super.dispose();
  }
}
