import 'dart:io';
import 'package:image_picker/image_picker.dart';
import 'package:image_cropper/image_cropper.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../utils/theme.dart';

class ImageService {
  static final ImagePicker _picker = ImagePicker();

  static bool get _isDesktopUnsupportedCrop =>
      Platform.isWindows || Platform.isLinux;

  static Future<File?> pickFromGallery() async {
    final XFile? image = await _picker.pickImage(
      source: ImageSource.gallery,
      maxWidth: 1024,
      maxHeight: 1024,
      imageQuality: 85,
    );
    
    if (image != null) {
      return File(image.path);
    }
    return null;
  }

  static Future<File?> pickFromCamera() async {
    try {
      final XFile? image = await _picker.pickImage(
        source: ImageSource.camera,
        maxWidth: 1024,
        maxHeight: 1024,
        imageQuality: 85,
      );

      if (image != null) {
        return File(image.path);
      }
      return null;
    } on MissingPluginException {
      // Desktop camera implementation may be unavailable depending on platform/plugins.
      return pickFromGallery();
    } on StateError {
      // Windows image_picker may require a camera delegate; fallback to gallery instead of failing.
      return pickFromGallery();
    }
  }

  static Future<File?> cropImage(File imageFile) async {
    if (_isDesktopUnsupportedCrop) {
      return imageFile;
    }

    try {
      final CroppedFile? croppedFile = await ImageCropper().cropImage(
        sourcePath: imageFile.path,
        uiSettings: [
          AndroidUiSettings(
            toolbarTitle: 'Crop Image',
            toolbarColor: AppColors.primary,
            toolbarWidgetColor: Colors.white,
            initAspectRatio: CropAspectRatioPreset.square,
            lockAspectRatio: false,
          ),
          IOSUiSettings(
            title: 'Crop Image',
          ),
        ],
      );

      if (croppedFile != null) {
        return File(croppedFile.path);
      }
      return imageFile;
    } on MissingPluginException {
      // If cropper plugin is not available on this platform, continue with the original file.
      return imageFile;
    }
  }

  static Future<File?> pickAndCropImage({required ImageSource source}) async {
    File? image;
    
    if (source == ImageSource.camera) {
      image = await pickFromCamera();
    } else {
      image = await pickFromGallery();
    }

    if (image != null) {
      return await cropImage(image);
    }
    return null;
  }
}
