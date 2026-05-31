import 'package:flutter/material.dart';
import 'package:lottie/lottie.dart';

import '../utils/theme.dart';

class AnalysisLoadingScreen extends StatefulWidget {
  final String scanType;

  const AnalysisLoadingScreen({super.key, required this.scanType});

  @override
  State<AnalysisLoadingScreen> createState() => _AnalysisLoadingScreenState();
}

class _AnalysisLoadingScreenState extends State<AnalysisLoadingScreen> with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 2200),
    )..repeat();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: false,
      child: Material(
        color: Colors.transparent,
        child: Stack(
          children: [
            Positioned.fill(
              child: AnimatedBuilder(
                animation: _controller,
                builder: (context, _) {
                  return Container(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors: [
                          Color.lerp(const Color(0xFFF5FBF6), const Color(0xFFE1F1E4), _controller.value)!,
                          Color.lerp(const Color(0xFFEAF6EC), const Color(0xFFD9EEDD), 1 - _controller.value)!,
                          Color.lerp(const Color(0xFFDDF0E1), const Color(0xFFF1FAF3), _controller.value)!,
                        ],
                      ),
                    ),
                  );
                },
              ),
            ),
            Positioned.fill(
              child: IgnorePointer(
                child: CustomPaint(
                  painter: _LeafScanPainter(_controller.value),
                ),
              ),
            ),
            SafeArea(
              child: Center(
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 24),
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      _AnimatedScanOrb(animation: _controller),
                      const SizedBox(height: 28),
                      const _TypingHeadline(),
                      const SizedBox(height: 12),
                      Text(
                        widget.scanType == 'compound'
                            ? 'Comparing chemical patterns and visual cues...'
                            : 'Comparing leaf patterns against trained AI features...',
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          color: AppColors.textSecondary,
                          fontSize: 14,
                          height: 1.5,
                        ),
                      ),
                      const SizedBox(height: 24),
                      SizedBox(
                        width: 180,
                        child: LinearProgressIndicator(
                          minHeight: 7,
                          borderRadius: BorderRadius.circular(999),
                          backgroundColor: AppColors.primary.withOpacity(0.12),
                          valueColor: AlwaysStoppedAnimation<Color>(AppColors.primary),
                        ),
                      ),
                      const SizedBox(height: 18),
                      const _ProcessingPill(),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _AnimatedScanOrb extends StatelessWidget {
  final AnimationController animation;

  const _AnimatedScanOrb({required this.animation});

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 220,
      height: 220,
      child: Stack(
        alignment: Alignment.center,
        children: [
          // Lottie Scanning Effect Animation
          Lottie.asset(
            'assets/animations/scanning_effect.json',
            fit: BoxFit.contain,
            repeat: true,
            reverse: false,
          ),
          // Fallback custom scan orb components for UI consistency
          Container(
            width: 168,
            height: 168,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: Colors.white.withOpacity(0.78),
              border: Border.all(color: Colors.white.withOpacity(0.9)),
              boxShadow: [
                BoxShadow(
                  color: AppColors.primary.withOpacity(0.16),
                  blurRadius: 32,
                  offset: const Offset(0, 18),
                ),
              ],
            ),
            child: Stack(
              alignment: Alignment.center,
              children: [
                Container(
                  width: 130,
                  height: 130,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: RadialGradient(
                      colors: [
                        AppColors.primary.withOpacity(0.10),
                        Colors.transparent,
                      ],
                    ),
                  ),
                ),
                const Icon(
                  Icons.eco_rounded,
                  size: 54,
                  color: AppColors.primary,
                ),
                Positioned(
                  bottom: 22,
                  child: Container(
                    width: 76,
                    height: 6,
                    decoration: BoxDecoration(
                      borderRadius: BorderRadius.circular(999),
                      gradient: LinearGradient(
                        colors: [
                          Colors.transparent,
                          AppColors.primary.withOpacity(0.55),
                          Colors.transparent,
                        ],
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _TypingHeadline extends StatelessWidget {
  const _TypingHeadline();

  @override
  Widget build(BuildContext context) {
    return TweenAnimationBuilder<double>(
      tween: Tween<double>(begin: 0, end: 1),
      duration: const Duration(milliseconds: 2200),
      builder: (context, value, child) {
        const text = 'Analyzing your plant...';
        final visible = (text.length * value).clamp(0, text.length).floor();
        return Column(
          children: [
            Text(
              text.substring(0, visible),
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontSize: 26,
                fontWeight: FontWeight.w800,
                letterSpacing: -0.4,
                color: AppColors.textPrimary,
              ),
            ),
            const SizedBox(height: 4),
            AnimatedOpacity(
              opacity: visible == text.length ? 1 : 0.35,
              duration: const Duration(milliseconds: 180),
              child: const Text(
                '|',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.w300,
                  color: AppColors.primary,
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}

class _ProcessingPill extends StatelessWidget {
  const _ProcessingPill();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.72),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: Colors.white.withOpacity(0.85)),
      ),
      child: const Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          SizedBox(
            width: 16,
            height: 16,
            child: CircularProgressIndicator(strokeWidth: 2.2),
          ),
          SizedBox(width: 10),
          Text(
            'AI is working in real time',
            style: TextStyle(
              fontSize: 13,
              fontWeight: FontWeight.w600,
              color: AppColors.textPrimary,
            ),
          ),
        ],
      ),
    );
  }
}

class _LeafScanPainter extends CustomPainter {
  final double progress;

  _LeafScanPainter(this.progress);

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2 - 20);

    final ringPaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.8
      ..color = AppColors.primary.withOpacity(0.10);

    for (var i = 0; i < 3; i++) {
      canvas.drawCircle(center, 120 + (i * 26), ringPaint);
    }

    final beamPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          Colors.transparent,
          AppColors.primary.withOpacity(0.10),
          AppColors.primary.withOpacity(0.24),
          Colors.transparent,
        ],
      ).createShader(Rect.fromCenter(center: center, width: size.width, height: size.height))
      ..strokeWidth = 2.5
      ..strokeCap = StrokeCap.round;

    final y = center.dy - 120 + (240 * progress);
    canvas.drawLine(Offset(center.dx - 130, y), Offset(center.dx + 130, y), beamPaint);
  }

  @override
  bool shouldRepaint(covariant _LeafScanPainter oldDelegate) => oldDelegate.progress != progress;
}