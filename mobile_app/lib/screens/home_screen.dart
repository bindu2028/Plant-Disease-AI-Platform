import 'package:flutter/material.dart';
import 'dashboard_screen.dart';
import 'scan_screen.dart';
import 'history_screen.dart';
import 'profile_screen.dart';
import 'compounds_screen.dart';
import 'treatments_screen.dart';
import '../utils/app_motion.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _currentIndex = 0;

  late final List<Widget> _pages = [
    DashboardScreen(
      onOpenScan: () => _setTab(1),
      onOpenHistory: () => _setTab(2),
      onOpenTreatments: _openTreatments,
      onOpenCompounds: _openCompounds,
    ),
    const ScanScreen(),
    const HistoryScreen(),
    const ProfileScreen(),
  ];

  void _setTab(int index) {
    setState(() => _currentIndex = index);
  }

  void _openCompounds() {
    Navigator.of(context).push(
      AppMotion.slideFadeRoute(const CompoundsScreen()),
    );
  }

  void _openTreatments() {
    Navigator.of(context).push(
      AppMotion.slideFadeRoute(const TreatmentsScreen()),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _pages[_currentIndex],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _currentIndex,
        onDestinationSelected: _setTab,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.camera_alt_outlined),
            selectedIcon: Icon(Icons.camera_alt),
            label: 'Scan',
          ),
          NavigationDestination(
            icon: Icon(Icons.history_outlined),
            selectedIcon: Icon(Icons.history),
            label: 'History',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
      ),
    );
  }
}
