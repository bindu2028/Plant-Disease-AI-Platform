import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

class AppMotion {
  static Route<T> slideFadeRoute<T>(Widget page, {Duration duration = const Duration(milliseconds: 420)}) {
    return PageRouteBuilder<T>(
      transitionDuration: duration,
      reverseTransitionDuration: Duration(milliseconds: (duration.inMilliseconds * 0.7).round()),
      pageBuilder: (_, __, ___) => page,
      transitionsBuilder: (_, animation, secondaryAnimation, child) {
        final fade = CurvedAnimation(parent: animation, curve: Curves.easeOutCubic);
        final slide = Tween<Offset>(
          begin: const Offset(0, 0.08),
          end: Offset.zero,
        ).animate(CurvedAnimation(parent: animation, curve: Curves.easeOutCubic));

        return FadeTransition(
          opacity: fade,
          child: SlideTransition(position: slide, child: child),
        );
      },
    );
  }

  static void lightTap() {
    HapticFeedback.lightImpact();
  }

  static void mediumTap() {
    HapticFeedback.mediumImpact();
  }

  static void success() {
    HapticFeedback.selectionClick();
  }

  static void showSnackBar(
    BuildContext context, {
    required String message,
    Color backgroundColor = const Color(0xFF1F5D49),
    IconData icon = Icons.info_outline_rounded,
  }) {
    ScaffoldMessenger.of(context)
      ..clearSnackBars()
      ..showSnackBar(
        SnackBar(
          behavior: SnackBarBehavior.floating,
          backgroundColor: backgroundColor,
          elevation: 8,
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
          margin: const EdgeInsets.fromLTRB(16, 0, 16, 20),
          duration: const Duration(seconds: 3),
          content: Row(
            children: [
              Icon(icon, color: Colors.white, size: 20),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  message,
                  style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w600),
                ),
              ),
            ],
          ),
        ),
      );
  }
}

class MotionButton extends StatefulWidget {
  final VoidCallback? onPressed;
  final Widget child;
  final bool loading;
  final double height;

  const MotionButton({
    super.key,
    required this.onPressed,
    required this.child,
    this.loading = false,
    this.height = 54,
  });

  @override
  State<MotionButton> createState() => _MotionButtonState();
}

class _MotionButtonState extends State<MotionButton> {
  bool _pressed = false;
  bool _hovered = false;

  void _setPressed(bool value) {
    if (_pressed == value) return;
    setState(() => _pressed = value);
  }

  void _setHovered(bool value) {
    if (_hovered == value) return;
    setState(() => _hovered = value);
  }

  @override
  Widget build(BuildContext context) {
    final isDisabled = widget.onPressed == null || widget.loading;
    final scale = _pressed ? 0.97 : (_hovered ? 1.01 : 1.0);

    return MouseRegion(
      cursor: isDisabled ? SystemMouseCursors.basic : SystemMouseCursors.click,
      onEnter: (_) => _setHovered(true),
      onExit: (_) => _setHovered(false),
      child: GestureDetector(
        onTapDown: isDisabled ? null : (_) => _setPressed(true),
        onTapCancel: isDisabled ? null : () => _setPressed(false),
        onTapUp: isDisabled
            ? null
            : (_) {
                _setPressed(false);
                AppMotion.lightTap();
                widget.onPressed?.call();
              },
        child: AnimatedScale(
          duration: const Duration(milliseconds: 120),
          curve: Curves.easeOut,
          scale: scale,
          child: AnimatedOpacity(
            duration: const Duration(milliseconds: 140),
            opacity: isDisabled ? 0.72 : 1,
            child: SizedBox(
              height: widget.height,
              child: FilledButton(
                onPressed: isDisabled ? null : widget.onPressed,
                child: widget.loading
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2.2, color: Colors.white),
                      )
                    : widget.child,
              ),
            ),
          ),
        ),
      ),
    );
  }
}