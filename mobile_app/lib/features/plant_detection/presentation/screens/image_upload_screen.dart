import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:permission_handler/permission_handler.dart';

import '../../domain/entities/detection_result.dart';
import '../viewmodels/detection_view_model.dart';
import '../widgets/primary_button.dart';
import 'result_screen.dart';

class ImageUploadScreen extends StatefulWidget {
  final DetectionViewModel viewModel;

  const ImageUploadScreen({super.key, required this.viewModel});

  @override
  State<ImageUploadScreen> createState() => _ImageUploadScreenState();
}

class _ImageUploadScreenState extends State<ImageUploadScreen> {
  final ImagePicker _picker = ImagePicker();
  File? _selectedImage;
  bool _isLoading = false;
  String? _error;

  Future<bool> _requestCameraPermission() async {
    if (!Platform.isAndroid) {
      return true;
    }

    final status = await Permission.camera.request();
    return status.isGranted;
  }

  Future<bool> _requestGalleryPermission() async {
    if (!Platform.isAndroid) {
      return true;
    }

    final photosStatus = await Permission.photos.request();
    if (photosStatus.isGranted || photosStatus.isLimited) {
      return true;
    }

    final storageStatus = await Permission.storage.request();
    return storageStatus.isGranted;
  }

  Future<void> _pickImage(ImageSource source) async {
    final hasPermission = source == ImageSource.camera
        ? await _requestCameraPermission()
        : await _requestGalleryPermission();

    if (!hasPermission) {
      setState(() {
        _error = source == ImageSource.camera
            ? 'Camera permission is required to capture an image.'
            : 'Gallery permission is required to choose an image.';
      });
      return;
    }

    final picked = await _picker.pickImage(source: source);
    if (picked == null) {
      return;
    }

    setState(() {
      _selectedImage = File(picked.path);
      _error = null;
    });
  }

  Future<void> _analyzeImage() async {
    if (_selectedImage == null) {
      setState(() {
        _error = 'Please select an image first.';
      });
      return;
    }

    try {
      setState(() {
        _error = null;
        _isLoading = true;
      });

      final DetectionResult result = await widget.viewModel.detect(_selectedImage!);

      if (!mounted) {
        return;
      }

      Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => ResultScreen(
            imageFile: _selectedImage!,
            result: result,
          ),
        ),
      );
    } catch (e) {
      setState(() {
        _error = e.toString().replaceFirst('Exception: ', '');
      });
    } finally {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final image = _selectedImage;

    return Scaffold(
      appBar: AppBar(title: const Text('Image Upload')),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Expanded(
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: image == null
                      ? const Center(
                          child: Text('No image selected yet.'),
                        )
                      : ClipRRect(
                          borderRadius: BorderRadius.circular(12),
                          child: Image.file(image, fit: BoxFit.cover),
                        ),
                ),
              ),
            ),
            if (_error != null) ...[
              const SizedBox(height: 12),
              Text(_error!, style: const TextStyle(color: Colors.red)),
            ],
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: PrimaryButton(
                    label: 'Camera',
                    onPressed: _isLoading
                        ? null
                        : () => _pickImage(ImageSource.camera),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: PrimaryButton(
                    label: 'Gallery',
                    onPressed: _isLoading
                        ? null
                        : () => _pickImage(ImageSource.gallery),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            PrimaryButton(
              label: 'Analyze',
              onPressed: _analyzeImage,
              loading: _isLoading,
            ),
          ],
        ),
      ),
    );
  }
}
