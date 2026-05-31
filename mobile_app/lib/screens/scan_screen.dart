import 'dart:io';

import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../services/api_service.dart';
import '../services/image_service.dart';
import '../utils/app_motion.dart';
import 'analysis_loading_screen.dart';
import '../utils/theme.dart';
import 'result_screen.dart';

class ScanScreen extends StatefulWidget {
  const ScanScreen({super.key});

  @override
  State<ScanScreen> createState() => _ScanScreenState();
}

class _ScanScreenState extends State<ScanScreen> with SingleTickerProviderStateMixin {
  static const String _heroTag = 'scan-hero-image';

  File? _selectedImage;
  String _scanType = 'disease';
  bool _isAnalyzing = false;
  String? _errorMessage;

  late final AnimationController _scanController;

  @override
  void initState() {
    super.initState();
    _scanController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1800),
    )..repeat();
  }

  @override
  void dispose() {
    _scanController.dispose();
    super.dispose();
  }

  Future<void> _pickImage(ImageSource source) async {
    if (_isAnalyzing) return;

    final image = await ImageService.pickAndCropImage(source: source);
    if (!mounted) return;

    if (image != null) {
      setState(() {
        _selectedImage = image;
        _errorMessage = null;
      });
    }
  }

  Future<void> _analyzeImage() async {
    if (_selectedImage == null || _isAnalyzing) return;

    setState(() {
      _isAnalyzing = true;
      _errorMessage = null;
    });

    final rootNavigator = Navigator.of(context, rootNavigator: true);

    try {
      final analysisFuture = _performAnalysis();

      showGeneralDialog<void>(
        context: context,
        barrierDismissible: false,
        barrierLabel: 'Analysis loading',
        barrierColor: Colors.black.withOpacity(0.28),
        transitionDuration: const Duration(milliseconds: 260),
        pageBuilder: (_, __, ___) => AnalysisLoadingScreen(scanType: _scanType),
        transitionBuilder: (_, animation, __, child) {
          return FadeTransition(
            opacity: CurvedAnimation(parent: animation, curve: Curves.easeOut),
            child: child,
          );
        },
      );

      final normalized = await analysisFuture;

      if (!mounted) return;

      if (rootNavigator.canPop()) {
        rootNavigator.pop();
      }

      await Navigator.of(context).push(
        AppMotion.slideFadeRoute(
          ResultScreen(
            imageFile: _selectedImage!,
            scanType: _scanType,
            response: normalized,
            heroTag: _heroTag,
          ),
        ),
      );
    } on SocketException {
      if (rootNavigator.canPop()) {
        rootNavigator.pop();
      }
      _showError('No internet connection. Check your Wi-Fi or mobile data.');
    } on FormatException {
      if (rootNavigator.canPop()) {
        rootNavigator.pop();
      }
      _showError('Received an invalid response from the server.');
    } catch (error) {
      if (rootNavigator.canPop()) {
        rootNavigator.pop();
      }
      _showError(_friendlyErrorMessage(error));
    } finally {
      if (mounted) {
        setState(() {
          _isAnalyzing = false;
        });
      }
    }
  }

  Map<String, dynamic>? _normalizeResponse(dynamic response) {
    if (response is! Map) return null;

    final normalized = Map<String, dynamic>.from(response);

    bool hasPredictionFields(Map<String, dynamic> data) {
      return data.containsKey('disease') ||
          data.containsKey('predicted_class') ||
          data.containsKey('classification') ||
          data.containsKey('confidence') ||
          data.containsKey('all_predictions') ||
          data.containsKey('is_healthy');
    }

    if (hasPredictionFields(normalized)) {
      return normalized;
    }

    final nestedResult = normalized['result'];
    if (nestedResult is Map) {
      final unwrapped = Map<String, dynamic>.from(nestedResult);
      if (hasPredictionFields(unwrapped)) {
        return unwrapped;
      }
    }

    final prediction = normalized['prediction'];
    if (prediction is Map) {
      final unwrapped = Map<String, dynamic>.from(prediction);
      if (hasPredictionFields(unwrapped)) {
        return unwrapped;
      }
    }

    return null;
  }

  Future<Map<String, dynamic>> _performAnalysis() async {
    final connectivity = await Connectivity().checkConnectivity();
    if (connectivity == ConnectivityResult.none) {
      throw const SocketException('No internet connection');
    }

    final apiService = ApiService();
    final response = _scanType == 'disease'
        ? await apiService.predictDisease(_selectedImage!, sync: true)
        : await apiService.predictCompound(_selectedImage!);

    final normalized = _normalizeResponse(response);
    if (normalized == null) {
      throw const FormatException('Invalid response from server');
    }

    return normalized;
  }

  String _friendlyErrorMessage(Object error) {
    final raw = error.toString();
    final cleaned = raw.startsWith('Exception: ') ? raw.substring('Exception: '.length).trim() : raw.trim();
    final message = cleaned.toLowerCase();

    if (message.contains('not a leaf') ||
        message.contains('does not appear to be a plant leaf') ||
        message.contains('does not appear to be a plant image')) {
      return 'The uploaded image is not a leaf. Please try again with a clear leaf image.';
    }
    if (message.contains('unauthorized') || message.contains('authentication') || message.contains('token')) {
      return 'Please log in again before analyzing images.';
    }
    if (message.contains('timeout')) {
      return 'The request timed out. Please try again.';
    }
    if (message.contains('network')) {
      return 'Network error. Please check your connection.';
    }
    if (cleaned.isNotEmpty && !message.contains('exception')) {
      return cleaned;
    }
    return 'Analysis failed. Please try again.';
  }

  void _showError(String message) {
    if (!mounted) return;

    setState(() {
      _errorMessage = message;
    });

    AppMotion.showSnackBar(
      context,
      message: message,
      backgroundColor: AppColors.error,
      icon: Icons.error_outline_rounded,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      extendBodyBehindAppBar: true,
      appBar: AppBar(
        title: const Text('Scan Plant'),
        backgroundColor: Colors.transparent,
        elevation: 0,
      ),
      body: Stack(
        children: [
          const _ScanBackdrop(),
          SafeArea(
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  _TypeToggle(
                    scanType: _scanType,
                    onChanged: _isAnalyzing
                        ? null
                        : (value) {
                            setState(() => _scanType = value);
                          },
                  ),
                  const SizedBox(height: 18),
                  Text(
                    _scanType == 'disease' ? 'Capture Plant Disease' : 'Upload Compound Image',
                    style: const TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.w800,
                      color: AppColors.textPrimary,
                      letterSpacing: -0.3,
                    ),
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'Frame the leaf inside the guide, or choose an image from gallery for instant analysis.',
                    style: TextStyle(
                      fontSize: 14,
                      height: 1.5,
                      color: AppColors.textSecondary,
                    ),
                  ),
                  const SizedBox(height: 22),
                  AnimatedBuilder(
                    animation: _scanController,
                    builder: (context, child) {
                      return _CameraFrameCard(
                        scanProgress: _scanController.value,
                        isScanning: _selectedImage == null || _isAnalyzing,
                        child: child!,
                      );
                    },
                    child: _selectedImage == null ? _buildEmptyPreview() : _buildImagePreview(),
                  ),
                  const SizedBox(height: 16),
                  if (_errorMessage != null) ...[
                    Container(
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: AppColors.error.withOpacity(0.08),
                        borderRadius: BorderRadius.circular(14),
                        border: Border.all(color: AppColors.error.withOpacity(0.2)),
                      ),
                      child: Row(
                        children: [
                          const Icon(Icons.error_outline, color: AppColors.error),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              _errorMessage!,
                              style: const TextStyle(color: AppColors.error),
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 16),
                  ],
                  Row(
                    children: [
                      Expanded(
                        child: _FloatingActionCard(
                          icon: Icons.camera_alt_rounded,
                          label: 'Camera',
                          onTap: _isAnalyzing ? null : () => _pickImage(ImageSource.camera),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _FloatingActionCard(
                          icon: Icons.photo_library_rounded,
                          label: 'Gallery',
                          onTap: _isAnalyzing ? null : () => _pickImage(ImageSource.gallery),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 18),
                  MotionButton(
                    onPressed: _selectedImage != null && !_isAnalyzing ? _analyzeImage : null,
                    loading: _isAnalyzing,
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        const Icon(Icons.search_rounded, color: Colors.white),
                        const SizedBox(width: 10),
                        Text(_isAnalyzing ? 'Scanning...' : 'Analyze Image'),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  if (_selectedImage != null)
                    TextButton(
                      onPressed: _isAnalyzing
                          ? null
                          : () {
                              setState(() => _selectedImage = null);
                            },
                      child: const Text('Clear Selected Image'),
                    ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyPreview() {
    return Container(
      height: 360,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(30),
        gradient: const LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Color(0xFFFFFFFF), Color(0xFFF1FAF3)],
        ),
      ),
      child: Stack(
        children: [
          Positioned(
            top: 18,
            left: 18,
            right: 18,
            child: _FrameCornerRow(
              alignment: MainAxisAlignment.spaceBetween,
              color: AppColors.primary.withOpacity(0.28),
            ),
          ),
          Positioned(
            bottom: 18,
            left: 18,
            right: 18,
            child: _FrameCornerRow(
              alignment: MainAxisAlignment.spaceBetween,
              color: AppColors.primary.withOpacity(0.28),
            ),
          ),
          Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  width: 120,
                  height: 120,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: RadialGradient(
                      colors: [
                        AppColors.primary.withOpacity(0.15),
                        Colors.transparent,
                      ],
                    ),
                  ),
                  child: const Icon(
                    Icons.center_focus_strong_rounded,
                    color: AppColors.primary,
                    size: 56,
                  ),
                ),
                const SizedBox(height: 18),
                const Text(
                  'Place a leaf inside the frame',
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                    color: AppColors.textPrimary,
                  ),
                ),
                const SizedBox(height: 8),
                const Text(
                  'A glowing scan line will guide the capture',
                  style: TextStyle(
                    fontSize: 13,
                    color: AppColors.textSecondary,
                  ),
                ),
              ],
            ),
          ),
          Positioned.fill(
            child: IgnorePointer(
              child: _ScanLine(animation: _scanController),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildImagePreview() {
    return Column(
      children: [
        Hero(
          tag: _heroTag,
          child: AnimatedContainer(
            duration: const Duration(milliseconds: 450),
            curve: Curves.easeOut,
            clipBehavior: Clip.antiAlias,
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(30),
              boxShadow: [
                BoxShadow(
                  color: AppColors.primary.withOpacity(0.18),
                  blurRadius: 28,
                  offset: const Offset(0, 14),
                ),
              ],
              border: Border.all(
                color: _isAnalyzing ? AppColors.primary : AppColors.primary.withOpacity(0.12),
                width: _isAnalyzing ? 3 : 1.5,
              ),
            ),
            child: Stack(
              children: [
                AnimatedOpacity(
                  opacity: _selectedImage != null ? 1 : 0,
                  duration: const Duration(milliseconds: 280),
                  child: Image.file(
                    _selectedImage!,
                    height: 360,
                    width: double.infinity,
                    fit: BoxFit.cover,
                  ),
                ),
                if (_isAnalyzing)
                  Positioned.fill(
                    child: Container(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [
                            Colors.white.withOpacity(0.0),
                            AppColors.primary.withOpacity(0.06),
                            AppColors.primary.withOpacity(0.20),
                          ],
                        ),
                      ),
                    ),
                  ),
                Positioned(
                  left: 16,
                  right: 16,
                  top: 16,
                  child: _PreviewBadge(
                    title: _scanType == 'disease' ? 'Disease mode' : 'Compound mode',
                    subtitle: _isAnalyzing ? 'Analyzing...' : 'Ready to scan',
                    icon: _isAnalyzing ? Icons.autorenew_rounded : Icons.check_circle_rounded,
                  ),
                ),
                if (_isAnalyzing)
                  Positioned.fill(
                    child: IgnorePointer(
                      child: _GlowSweep(animation: _scanController),
                    ),
                  ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 14),
        AnimatedOpacity(
          opacity: _selectedImage != null ? 1 : 0,
          duration: const Duration(milliseconds: 320),
          child: Row(
            children: [
              Expanded(
                child: _SmallStatChip(
                  icon: Icons.photo_size_select_actual_outlined,
                  text: 'Selected image',
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: _SmallStatChip(
                  icon: _isAnalyzing ? Icons.motion_photos_on : Icons.radar_rounded,
                  text: _isAnalyzing ? 'Scanning' : 'Frame locked',
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _ScanBackdrop extends StatelessWidget {
  const _ScanBackdrop();

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xFFF3FBF5), Color(0xFFEAF6ED), Color(0xFFE0F0E5)],
        ),
      ),
    );
  }
}

class _TypeToggle extends StatelessWidget {
  final String scanType;
  final ValueChanged<String>? onChanged;

  const _TypeToggle({required this.scanType, required this.onChanged});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.6),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Row(
        children: [
          Expanded(
            child: _ToggleItem(
              label: 'Disease',
              icon: Icons.bug_report_rounded,
              selected: scanType == 'disease',
              onTap: onChanged == null ? null : () => onChanged!('disease'),
            ),
          ),
          const SizedBox(width: 4),
          Expanded(
            child: _ToggleItem(
              label: 'Compound',
              icon: Icons.science_rounded,
              selected: scanType == 'compound',
              onTap: onChanged == null ? null : () => onChanged!('compound'),
            ),
          ),
        ],
      ),
    );
  }
}

class _ToggleItem extends StatelessWidget {
  final String label;
  final IconData icon;
  final bool selected;
  final VoidCallback? onTap;

  const _ToggleItem({required this.label, required this.icon, required this.selected, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(14),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 220),
          curve: Curves.easeOut,
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 12),
          decoration: BoxDecoration(
            color: selected ? AppColors.primary : Colors.transparent,
            borderRadius: BorderRadius.circular(14),
            boxShadow: selected
                ? [
                    BoxShadow(
                      color: AppColors.primary.withOpacity(0.18),
                      blurRadius: 14,
                      offset: const Offset(0, 8),
                    ),
                  ]
                : null,
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(icon, size: 18, color: selected ? Colors.white : AppColors.primary),
              const SizedBox(width: 8),
              Text(
                label,
                style: TextStyle(
                  color: selected ? Colors.white : AppColors.textPrimary,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _FloatingActionCard extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback? onTap;

  const _FloatingActionCard({required this.icon, required this.label, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(20),
        child: AnimatedOpacity(
          duration: const Duration(milliseconds: 180),
          opacity: onTap == null ? 0.6 : 1,
          child: Container(
            padding: const EdgeInsets.symmetric(vertical: 16),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.92),
              borderRadius: BorderRadius.circular(20),
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withOpacity(0.05),
                  blurRadius: 18,
                  offset: const Offset(0, 8),
                ),
              ],
            ),
            child: Column(
              children: [
                Container(
                  width: 52,
                  height: 52,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: const LinearGradient(colors: [AppColors.primary, AppColors.primaryLight]),
                    boxShadow: [
                      BoxShadow(
                        color: AppColors.primary.withOpacity(0.25),
                        blurRadius: 16,
                        offset: const Offset(0, 8),
                      ),
                    ],
                  ),
                  child: Icon(icon, color: Colors.white),
                ),
                const SizedBox(height: 12),
                Text(
                  label,
                  style: const TextStyle(
                    fontWeight: FontWeight.w700,
                    color: AppColors.textPrimary,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _CameraFrameCard extends StatelessWidget {
  final Widget child;
  final double scanProgress;
  final bool isScanning;

  const _CameraFrameCard({required this.child, required this.scanProgress, required this.isScanning});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(2),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(32),
        gradient: LinearGradient(
          colors: isScanning
              ? [AppColors.primary.withOpacity(0.15), AppColors.primaryLight.withOpacity(0.55), AppColors.primary.withOpacity(0.15)]
              : const [Colors.white, Colors.white],
        ),
        boxShadow: [
          BoxShadow(
            color: AppColors.primary.withOpacity(isScanning ? 0.12 : 0.08),
            blurRadius: 28,
            offset: const Offset(0, 16),
          ),
        ],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(30),
        child: Stack(
          children: [
            child,
            Positioned.fill(
              child: IgnorePointer(
                child: CustomPaint(
                  painter: _FramePainter(progress: scanProgress, active: isScanning),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _FramePainter extends CustomPainter {
  final double progress;
  final bool active;

  _FramePainter({required this.progress, required this.active});

  @override
  void paint(Canvas canvas, Size size) {
    final borderPaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.4
      ..color = AppColors.primary.withOpacity(active ? 0.6 : 0.18);

    final rect = RRect.fromRectAndRadius(
      Rect.fromLTWH(10, 10, size.width - 20, size.height - 20),
      const Radius.circular(24),
    );
    canvas.drawRRect(rect, borderPaint);

    if (active) {
      final glowPaint = Paint()
        ..shader = LinearGradient(
          colors: [Colors.transparent, AppColors.primary.withOpacity(0.35), Colors.transparent],
        ).createShader(Rect.fromLTWH(0, 0, size.width, size.height))
        ..strokeWidth = 3.5
        ..strokeCap = StrokeCap.round;

      final y = 18 + (size.height - 36) * progress;
      canvas.drawLine(Offset(18, y), Offset(size.width - 18, y), glowPaint);
    }

    final cornerPaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 4
      ..color = AppColors.primary;

    const cornerLength = 28.0;
    final left = 12.0;
    final top = 12.0;
    final right = size.width - 12.0;
    final bottom = size.height - 12.0;

    canvas.drawLine(Offset(left, top + cornerLength), Offset(left, top), cornerPaint);
    canvas.drawLine(Offset(left, top), Offset(left + cornerLength, top), cornerPaint);
    canvas.drawLine(Offset(right - cornerLength, top), Offset(right, top), cornerPaint);
    canvas.drawLine(Offset(right, top), Offset(right, top + cornerLength), cornerPaint);
    canvas.drawLine(Offset(left, bottom - cornerLength), Offset(left, bottom), cornerPaint);
    canvas.drawLine(Offset(left, bottom), Offset(left + cornerLength, bottom), cornerPaint);
    canvas.drawLine(Offset(right - cornerLength, bottom), Offset(right, bottom), cornerPaint);
    canvas.drawLine(Offset(right, bottom - cornerLength), Offset(right, bottom), cornerPaint);
  }

  @override
  bool shouldRepaint(covariant _FramePainter oldDelegate) {
    return oldDelegate.progress != progress || oldDelegate.active != active;
  }
}

class _ScanLine extends StatelessWidget {
  final AnimationController animation;

  const _ScanLine({required this.animation});

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: animation,
      builder: (_, __) {
        return CustomPaint(
          painter: _ScanLinePainter(animation.value),
        );
      },
    );
  }
}

class _ScanLinePainter extends CustomPainter {
  final double progress;

  _ScanLinePainter(this.progress);

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..shader = LinearGradient(
        colors: [Colors.transparent, AppColors.primary.withOpacity(0.45), Colors.transparent],
      ).createShader(Rect.fromLTWH(0, 0, size.width, size.height))
      ..strokeWidth = 2;

    final y = 20 + (size.height - 40) * progress;
    canvas.drawLine(Offset(24, y), Offset(size.width - 24, y), paint);
  }

  @override
  bool shouldRepaint(covariant _ScanLinePainter oldDelegate) => oldDelegate.progress != progress;
}

class _GlowSweep extends StatelessWidget {
  final AnimationController animation;

  const _GlowSweep({required this.animation});

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: animation,
      builder: (context, _) {
        return Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment(-1.0 + (animation.value * 2), -1),
              end: Alignment(1.0 + (animation.value * 2), 1),
              colors: [
                Colors.transparent,
                AppColors.primary.withOpacity(0.05),
                AppColors.primary.withOpacity(0.20),
                Colors.transparent,
              ],
              stops: const [0.25, 0.45, 0.55, 0.75],
            ),
          ),
        );
      },
    );
  }
}

class _PreviewBadge extends StatelessWidget {
  final String title;
  final String subtitle;
  final IconData icon;

  const _PreviewBadge({required this.title, required this.subtitle, required this.icon});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.88),
        borderRadius: BorderRadius.circular(18),
      ),
      child: Row(
        children: [
          Container(
            width: 40,
            height: 40,
            decoration: BoxDecoration(
              color: AppColors.primary.withOpacity(0.10),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(icon, color: AppColors.primary),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontWeight: FontWeight.w700,
                    color: AppColors.textPrimary,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  subtitle,
                  style: const TextStyle(fontSize: 12, color: AppColors.textSecondary),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _SmallStatChip extends StatelessWidget {
  final IconData icon;
  final String text;

  const _SmallStatChip({required this.icon, required this.text});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.8),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(icon, size: 16, color: AppColors.primary),
          const SizedBox(width: 8),
          Flexible(
            child: Text(
              text,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w600,
                color: AppColors.textPrimary,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _FrameCornerRow extends StatelessWidget {
  final MainAxisAlignment alignment;
  final Color color;

  const _FrameCornerRow({required this.alignment, required this.color});

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: alignment,
      children: [
        Container(width: 36, height: 4, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(8))),
        Container(width: 4, height: 36, decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(8))),
      ],
    );
  }
}