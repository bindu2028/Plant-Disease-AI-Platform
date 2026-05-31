// LOTTIE ANIMATIONS INTEGRATION GUIDE
// This file demonstrates how to use Lottie animations in the PlantGuard AI app

// ============================================================================
// 1. BASIC LOTTIE USAGE PATTERN
// ============================================================================

import 'package:lottie/lottie.dart';

// Simple Lottie animation with default settings
SizedBox(
  width: 200,
  height: 200,
  child: Lottie.asset(
    'assets/animations/plant_growth.json',
    fit: BoxFit.contain,
  ),
);

// ============================================================================
// 2. LOTTIE ANIMATION OPTIONS
// ============================================================================

// Full control over Lottie behavior
Lottie.asset(
  'assets/animations/scanning_effect.json',
  fit: BoxFit.contain,      // How to fit animation in container
  repeat: true,             // Loop animation (default: true)
  reverse: false,           // Play in reverse after completion (default: false)
  animate: true,            // Start animation automatically (default: true)
  onLoaded: (composition) {
    // Called when animation is loaded
    print('Animation loaded: ${composition.duration}ms');
  },
  errorBuilder: (context, error, stackTrace) {
    // Fallback widget if animation fails to load
    return Icon(Icons.error);
  },
);

// ============================================================================
// 3. ANIMATIONS AVAILABLE IN THE APP
// ============================================================================

// Landing Page (Splash Screen)
// Location: assets/animations/plant_growth.json
// Usage: Displays plant growth animation during app startup
// Features:
//   - 2 second duration
//   - Stem grows with leaves appearing
//   - Smooth easing for natural feel
// Integration: lib/screens/splash_screen.dart

// Analysis Loading Screen
// Location: assets/animations/scanning_effect.json
// Usage: Shows scanning progress during AI analysis
// Features:
//   - 4 second duration (240 frames @ 60fps)
//   - Expanding circles with pulsing effect
//   - Center dot scale animation
// Integration: lib/screens/analysis_loading_screen.dart

// ============================================================================
// 4. CUSTOM THEME COLORS & STYLES
// ============================================================================

// Primary Green Palette (from AppColors in theme.dart)
const Color primary = Color(0xFF2E7D32);           // Dark green
const Color primaryLight = Color(0xFF60AD5E);     // Light green
const Color primaryDark = Color(0xFF005005);      // Very dark green
const Color secondary = Color(0xFF81C784);        // Medium green

// Usage in Widgets
Container(
  color: AppColors.primary,  // Use primary green for main elements
  child: Text(
    'Your Text',
    style: TextStyle(color: AppColors.textPrimary), // Consistent text color
  ),
);

// ============================================================================
// 5. APPLYING THEME ACROSS SCREENS
// ============================================================================

// In main.dart or App widget:
MaterialApp(
  title: 'PlantGuard AI',
  theme: AppTheme.lightTheme,  // Apply custom theme globally
  home: const SplashScreen(),
);

// All screens automatically get:
// - Green color scheme (primary: #2E7D32)
// - Poppins typography
// - Rounded corners (12-16px border radius)
// - Soft shadows
// - Material 3 design

// ============================================================================
// 6. SCREEN-BY-SCREEN THEME VERIFICATION
// ============================================================================

// ✓ splash_screen.dart
//   - Uses AppColors.primary, primaryLight, secondary
//   - Rounded gradient containers
//   - Lottie plant_growth.json animation
//   - Theme-consistent buttons with rounded corners

// ✓ analysis_loading_screen.dart
//   - Uses AppColors.primary for scan orb
//   - Animated gradient background
//   - Lottie scanning_effect.json animation
//   - Text colors match AppColors.textPrimary, textSecondary

// ✓ result_screen.dart
//   - Uses AppColors disease severity colors (healthy, fungal, viral, etc.)
//   - Rounded cards from CardTheme (16px border radius)
//   - Consistent text styles from TextTheme
//   - Hero image transition

// ✓ scan_screen.dart
//   - Camera frame with theme colors
//   - Floating action buttons with primary color
//   - Glowing border using AppColors.primary
//   - Hero image tag for smooth transitions

// ✓ login_screen.dart, register_screen.dart
//   - Input fields use InputDecorationTheme (12px border radius)
//   - Buttons use ElevatedButtonTheme (gradient from primary to primaryLight)
//   - Text matches TextTheme hierarchy

// ✓ home_screen.dart, history_screen.dart, profile_screen.dart
//   - Bottom navigation uses theme colors
//   - Cards use CardTheme (rounded 16px)
//   - Text colors consistent with AppColors

// ============================================================================
// 7. PERFORMANCE CONSIDERATIONS
// ============================================================================

// Lottie is lightweight and optimized:
// - plant_growth.json: ~2KB
// - scanning_effect.json: ~3KB
// - No external dependencies beyond lottie package
// - Animations use GPU rendering for smooth 60fps

// For best performance:
// - Use preloaded Lottie assets (bundled in APK)
// - Avoid loading remote animations
// - Set repeat: true for continuous animations
// - Use fit: BoxFit.contain to maintain aspect ratio

// ============================================================================
// 8. CUSTOMIZING ANIMATIONS
// ============================================================================

// To replace animations:
// 1. Download from lottiefiles.com
// 2. Place in assets/animations/
// 3. Update pubspec.yaml (already includes assets/animations/)
// 4. Replace Lottie.asset() path

// Example: Replacing plant_growth.json
// Old: 'assets/animations/plant_growth.json'
// New: 'assets/animations/your_custom_animation.json'

// ============================================================================
// 9. ICON & TEXT STYLING HIERARCHY
// ============================================================================

// From AppTheme in theme.dart:
// - Headline (34px, w800, letterSpacing: -0.4)
// - Title (20px, w600)
// - Body (16px, w500)
// - Label (14px, w600)
// - Caption (12px, w400)

// Applied via GoogleFonts.poppins()
// Ensures consistent typography across app

// ============================================================================
// 10. COLOR USAGE GUIDELINES
// ============================================================================

// PRIMARY COLOR (#2E7D32 - Green)
// Used for: Main CTA buttons, active states, primary accents
AppColors.primary

// PRIMARY LIGHT (#60AD5E - Lighter Green)
// Used for: Hover states, secondary elements, gradients
AppColors.primaryLight

// SECONDARY (#81C784 - Medium Green)
// Used for: Secondary accent, supporting elements
AppColors.secondary

// TEXT COLORS
AppColors.textPrimary       // #212121 - Main text
AppColors.textSecondary     // #757575 - Secondary text
AppColors.textHint          // #BDBDBD - Hint/placeholder text

// STATUS COLORS
AppColors.healthy    // #4CAF50 - Green (no disease)
AppColors.success    // #388E3C - Dark green (positive)
AppColors.warning    // #F57C00 - Orange
AppColors.error      // #D32F2F - Red (disease detected)

// ============================================================================
// 11. MIGRATION TO BETTER LOTTIE ANIMATIONS
// ============================================================================

// Current animations are placeholders. To upgrade:
// 1. Visit https://lottiefiles.com
// 2. Search for:
//    - "plant growth" or "leaf animation"
//    - "scanning" or "radar"
// 3. Download as Lottie JSON
// 4. Place files in assets/animations/
// 5. They work seamlessly with existing Lottie.asset() calls

// Recommended free animations:
// - Plant Growth: search "plant animation"
// - Scanning: search "radar animation" or "scanning"

// ============================================================================
