import 'dart:ui';
import 'package:flutter/material.dart';
import 'theme.dart';

/// Advanced UI Effects & Components Library
/// Features: Glassmorphism, Gradients, Animations, Shadows

// ============================================================================
// 1. GLASSMORPHISM COMPONENTS
// ============================================================================

/// Glassmorphic card with blur and frosted glass effect
class GlassmorphicCard extends StatefulWidget {
  final Widget child;
  final double blur;
  final double opacity;
  final EdgeInsets padding;
  final BorderRadius borderRadius;
  final Color glassColor;
  final VoidCallback? onTap;

  const GlassmorphicCard({
    super.key,
    required this.child,
    this.blur = 10.0,
    this.opacity = 0.1,
    this.padding = const EdgeInsets.all(16),
    this.borderRadius = const BorderRadius.all(Radius.circular(20)),
    this.glassColor = Colors.white,
    this.onTap,
  });

  @override
  State<GlassmorphicCard> createState() => _GlassmorphicCardState();
}

class _GlassmorphicCardState extends State<GlassmorphicCard>
    with SingleTickerProviderStateMixin {
  late AnimationController _hoverController;
  late Animation<double> _hoverAnimation;

  @override
  void initState() {
    super.initState();
    _hoverController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 300),
    );
    _hoverAnimation =
        Tween<double>(begin: 0.0, end: 1.0).animate(_hoverController);
  }

  @override
  void dispose() {
    _hoverController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onEnter: (_) => _hoverController.forward(),
      onExit: (_) => _hoverController.reverse(),
      child: GestureDetector(
        onTap: widget.onTap,
        child: AnimatedBuilder(
          animation: _hoverAnimation,
          builder: (context, child) {
            return ClipRRect(
              borderRadius: widget.borderRadius,
              child: BackdropFilter(
                filter: ImageFilter.blur(
                  sigmaX: widget.blur,
                  sigmaY: widget.blur,
                ),
                child: Container(
                  padding: widget.padding,
                  decoration: BoxDecoration(
                    borderRadius: widget.borderRadius,
                    border: Border.all(
                      color: Colors.white
                          .withValues(alpha: 0.2 + (_hoverAnimation.value * 0.1)),
                      width: 1.5,
                    ),
                    color: widget.glassColor.withValues(
                      alpha: widget.opacity + (_hoverAnimation.value * 0.05),
                    ),
                    boxShadow: [
                      BoxShadow(
                        color: Colors.black
                            .withValues(alpha: 0.05 + (_hoverAnimation.value * 0.03)),
                        blurRadius: 10 + (_hoverAnimation.value * 5),
                        offset: const Offset(0, 5),
                      ),
                    ],
                  ),
                  child: Transform.scale(
                    scale: 1.0 + (_hoverAnimation.value * 0.02),
                    child: child,
                  ),
                ),
              ),
            );
          },
          child: widget.child,
        ),
      ),
    );
  }
}

// ============================================================================
// 2. GRADIENT BUTTONS
// ============================================================================

/// Gradient button with advanced shadow and ripple effect
class GradientButton extends StatefulWidget {
  final String label;
  final VoidCallback onPressed;
  final Gradient? gradient;
  final double elevation;
  final BorderRadius borderRadius;
  final double width;
  final double height;
  final TextStyle? textStyle;
  final IconData? icon;

  const GradientButton({
    super.key,
    required this.label,
    required this.onPressed,
    this.gradient,
    this.elevation = 8.0,
    this.borderRadius = const BorderRadius.all(Radius.circular(12)),
    this.width = double.infinity,
    this.height = 56,
    this.textStyle,
    this.icon,
  });

  @override
  State<GradientButton> createState() => _GradientButtonState();
}

class _GradientButtonState extends State<GradientButton>
    with SingleTickerProviderStateMixin {
  late AnimationController _pressController;
  late Animation<double> _pressAnimation;

  @override
  void initState() {
    super.initState();
    _pressController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 200),
    );
    _pressAnimation =
        Tween<double>(begin: 1.0, end: 0.95).animate(_pressController);
  }

  @override
  void dispose() {
    _pressController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final defaultGradient = LinearGradient(
      colors: [AppColors.primary, AppColors.primaryLight],
      begin: Alignment.topLeft,
      end: Alignment.bottomRight,
    );

    return GestureDetector(
      onTapDown: (_) => _pressController.forward(),
      onTapUp: (_) {
        _pressController.reverse();
        widget.onPressed();
      },
      onTapCancel: () => _pressController.reverse(),
      child: AnimatedBuilder(
        animation: _pressAnimation,
        builder: (context, child) {
          return Transform.scale(
            scale: _pressAnimation.value,
            child: Container(
              width: widget.width,
              height: widget.height,
              decoration: BoxDecoration(
                borderRadius: widget.borderRadius,
                gradient: widget.gradient ?? defaultGradient,
                boxShadow: [
                  BoxShadow(
                    color: AppColors.primary.withOpacity(0.3),
                    blurRadius: widget.elevation,
                    offset: Offset(0, widget.elevation / 2),
                  ),
                  BoxShadow(
                    color: AppColors.primaryLight.withOpacity(0.15),
                    blurRadius: widget.elevation * 1.5,
                    offset: Offset(0, widget.elevation),
                  ),
                ],
              ),
              child: Material(
                color: Colors.transparent,
                child: InkWell(
                  onTap: widget.onPressed,
                  borderRadius: widget.borderRadius,
                  splashColor: Colors.white.withOpacity(0.3),
                  highlightColor: Colors.white.withOpacity(0.1),
                  child: Center(
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        if (widget.icon != null) ...[
                          Icon(widget.icon, color: Colors.white, size: 20),
                          const SizedBox(width: 10),
                        ],
                        Text(
                          widget.label,
                          style: widget.textStyle ??
                              const TextStyle(
                                color: Colors.white,
                                fontSize: 16,
                                fontWeight: FontWeight.w600,
                                letterSpacing: 0.5,
                              ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

// ============================================================================
// 3. ANIMATED ICONS
// ============================================================================

/// Icon with multiple animation states (rotate, scale, bounce)
class AdvancedAnimatedIcon extends StatefulWidget {
  final IconData icon;
  final Color color;
  final double size;
  final AnimationType animationType;
  final Duration duration;
  final bool animate;

  const AdvancedAnimatedIcon({
    super.key,
    required this.icon,
    this.color = AppColors.primary,
    this.size = 24,
    this.animationType = AnimationType.rotate,
    this.duration = const Duration(seconds: 2),
    this.animate = true,
  });

  @override
  State<AdvancedAnimatedIcon> createState() => _AdvancedAnimatedIconState();
}

enum AnimationType { rotate, scale, bounce, pulse }

class _AdvancedAnimatedIconState extends State<AdvancedAnimatedIcon>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;
  late Animation<double> _animation;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: widget.duration,
    );

    if (widget.animate) {
      _controller.repeat();
    }

    _setupAnimation();
  }

  void _setupAnimation() {
    switch (widget.animationType) {
      case AnimationType.rotate:
        _animation = Tween<double>(begin: 0.0, end: 1.0).animate(_controller);
        break;
      case AnimationType.scale:
        _animation = Tween<double>(begin: 1.0, end: 1.15).animate(
          CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
        );
        break;
      case AnimationType.bounce:
        _animation = Tween<double>(begin: 0.0, end: 1.0).animate(
          CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
        );
        break;
      case AnimationType.pulse:
        _animation = Tween<double>(begin: 0.8, end: 1.0).animate(
          CurvedAnimation(parent: _controller, curve: Curves.easeInOut),
        );
        break;
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Widget _buildAnimatedWidget(Widget child) {
    switch (widget.animationType) {
      case AnimationType.rotate:
        return Transform.rotate(angle: _animation.value * 6.28, child: child);
      case AnimationType.scale:
        return Transform.scale(scale: _animation.value, child: child);
      case AnimationType.bounce:
        return Transform.translate(
          offset: Offset(0, _animation.value * -6),
          child: child,
        );
      case AnimationType.pulse:
        return Transform.scale(scale: _animation.value, child: child);
    }
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _animation,
      builder: (context, child) {
        return _buildAnimatedWidget(child!);
      },
      child: Icon(
        widget.icon,
        color: widget.color,
        size: widget.size,
      ),
    );
  }
}

// ============================================================================
// 4. SHADOW DEPTH EFFECTS
// ============================================================================

/// Container with realistic shadow depth levels
class DepthShadow extends StatelessWidget {
  final Widget child;
  final ShadowDepth depth;
  final BorderRadius borderRadius;

  const DepthShadow({
    super.key,
    required this.child,
    this.depth = ShadowDepth.medium,
    this.borderRadius = const BorderRadius.all(Radius.circular(12)),
  });

  List<BoxShadow> _getShadows() {
    switch (depth) {
      case ShadowDepth.subtle:
        return [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 2,
            offset: const Offset(0, 1),
          ),
        ];
      case ShadowDepth.light:
        return [
          BoxShadow(
            color: Colors.black.withOpacity(0.08),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ];
      case ShadowDepth.medium:
        return [
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 8,
            offset: const Offset(0, 4),
          ),
          BoxShadow(
            color: Colors.black.withOpacity(0.06),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ];
      case ShadowDepth.strong:
        return [
          BoxShadow(
            color: Colors.black.withOpacity(0.15),
            blurRadius: 16,
            offset: const Offset(0, 8),
          ),
          BoxShadow(
            color: Colors.black.withOpacity(0.1),
            blurRadius: 8,
            offset: const Offset(0, 4),
          ),
        ];
      case ShadowDepth.dramatic:
        return [
          BoxShadow(
            color: Colors.black.withOpacity(0.2),
            blurRadius: 24,
            offset: const Offset(0, 12),
          ),
          BoxShadow(
            color: Colors.black.withOpacity(0.12),
            blurRadius: 12,
            offset: const Offset(0, 6),
          ),
        ];
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        borderRadius: borderRadius,
        boxShadow: _getShadows(),
      ),
      child: ClipRRect(
        borderRadius: borderRadius,
        child: child,
      ),
    );
  }
}

enum ShadowDepth { subtle, light, medium, strong, dramatic }

// ============================================================================
// 5. SCROLL ANIMATIONS
// ============================================================================

/// ListView with smooth scroll-triggered animations
class AnimatedScrollView extends StatefulWidget {
  final List<Widget> children;
  final ScrollPhysics physics;
  final EdgeInsets padding;

  const AnimatedScrollView({
    super.key,
    required this.children,
    this.physics = const BouncingScrollPhysics(),
    this.padding = const EdgeInsets.all(16),
  });

  @override
  State<AnimatedScrollView> createState() => _AnimatedScrollViewState();
}

class _AnimatedScrollViewState extends State<AnimatedScrollView> {
  final ScrollController _scrollController = ScrollController();
  late List<double> _itemOpacities;
  late List<double> _itemScales;

  @override
  void initState() {
    super.initState();
    _itemOpacities = List.filled(widget.children.length, 0.0);
    _itemScales = List.filled(widget.children.length, 0.8);
    _scrollController.addListener(_onScroll);
  }

  void _onScroll() {
    for (int i = 0; i < widget.children.length; i++) {
      final itemHeight = 120.0; // Approximate item height
      final itemPosition = i * itemHeight;
      final viewportCenter = _scrollController.offset + 200;

      final distance = (itemPosition - viewportCenter).abs();
      final maxDistance = 400.0;

      setState(() {
        _itemOpacities[i] = (1.0 - (distance / maxDistance)).clamp(0.0, 1.0);
        _itemScales[i] =
            (0.85 + (0.15 * _itemOpacities[i])).clamp(0.85, 1.0);
      });
    }
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ListView.builder(
      controller: _scrollController,
      physics: widget.physics,
      padding: widget.padding,
      itemCount: widget.children.length,
      itemBuilder: (context, index) {
        return AnimatedOpacity(
          opacity: _itemOpacities[index],
          duration: const Duration(milliseconds: 300),
          child: Transform.scale(
            scale: _itemScales[index],
            alignment: Alignment.center,
            child: widget.children[index],
          ),
        );
      },
    );
  }
}

// ============================================================================
// 6. ENHANCED CARD WITH ALL EFFECTS
// ============================================================================

/// Complete card combining multiple effects
class AdvancedCard extends StatelessWidget {
  final Widget child;
  final bool useGlassmorphism;
  final ShadowDepth shadowDepth;
  final bool enableHoverScale;
  final VoidCallback? onTap;
  final EdgeInsets padding;
  final BorderRadius borderRadius;

  const AdvancedCard({
    super.key,
    required this.child,
    this.useGlassmorphism = false,
    this.shadowDepth = ShadowDepth.medium,
    this.enableHoverScale = true,
    this.onTap,
    this.padding = const EdgeInsets.all(16),
    this.borderRadius = const BorderRadius.all(Radius.circular(16)),
  });

  @override
  Widget build(BuildContext context) {
    if (useGlassmorphism) {
      return GlassmorphicCard(
        padding: padding,
        borderRadius: borderRadius,
        onTap: onTap,
        child: child,
      );
    }

    return DepthShadow(
      depth: shadowDepth,
      borderRadius: borderRadius,
      child: GestureDetector(
        onTap: onTap,
        child: Container(
          padding: padding,
          decoration: BoxDecoration(
            borderRadius: borderRadius,
            color: Colors.white,
          ),
          child: child,
        ),
      ),
    );
  }
}
