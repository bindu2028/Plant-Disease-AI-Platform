# Tests for non-leaf rejection in the leaf heuristic

import os
import sys
import tempfile

from PIL import Image, ImageDraw


sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'model'))

from predict import _check_is_leaf_image


def _write_temp_image(image):
    temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
    temp_file.close()
    image.save(temp_file.name, format='JPEG')
    return temp_file.name


def test_skin_tone_photo_is_rejected_as_leaf():
    image = Image.new('RGB', (224, 224), color=(205, 160, 130))
    draw = ImageDraw.Draw(image)
    draw.rectangle((20, 20, 70, 70), fill=(60, 140, 60))
    image_path = _write_temp_image(image)

    try:
        is_leaf, details = _check_is_leaf_image(image_path)

        assert is_leaf is False
        assert details['skin_ratio'] > 0.0
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)