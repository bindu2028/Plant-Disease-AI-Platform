# Plant Disease Prediction Module — PyTorch
# MobileNetV2 transfer learning, 5-class classification

import os
import json
import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image

# Default class labels
DEFAULT_CLASS_LABELS = {
    0: 'Bacteria',
    1: 'Fungi',
    2: 'Healthy',
    3: 'Pests',
    4: 'Virus',
}

_model_cache = None
_labels_cache = None

IMG_SIZE = 224
_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(IMG_SIZE),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])

_tta_transforms = [
    transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(IMG_SIZE),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]),
    transforms.Compose([
        transforms.Resize(288),
        transforms.CenterCrop(IMG_SIZE),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]),
    transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(IMG_SIZE),
        transforms.RandomHorizontalFlip(p=1.0),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ]),
]


def load_class_labels(labels_path=None):
    global _labels_cache
    if _labels_cache is not None:
        return _labels_cache
    if labels_path is None:
        labels_path = os.path.join(os.path.dirname(__file__), 'class_labels.json')
    if os.path.exists(labels_path):
        with open(labels_path, 'r') as f:
            labels = json.load(f)
            _labels_cache = {int(k): v for k, v in labels.items()}
            return _labels_cache
    _labels_cache = dict(DEFAULT_CLASS_LABELS)
    return _labels_cache


def _build_model(num_classes=5):
    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, 256),
        nn.ReLU(inplace=True),
        nn.Dropout(0.2),
        nn.Linear(256, num_classes),
    )
    return model


def load_disease_model(model_path=None):
    global _model_cache, _labels_cache
    if _model_cache is not None:
        return _model_cache

    if model_path is None:
        model_dir = os.path.dirname(__file__)
        model_path = os.path.join(model_dir, 'plant_disease_model.pth')

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"No model file found at {model_path}. Train a model first."
        )

    print(f"Loading model from: {model_path}")
    checkpoint = torch.load(model_path, map_location='cpu', weights_only=False)
    class_names = checkpoint.get('class_names', list(DEFAULT_CLASS_LABELS.values()))
    # Keep label mapping coupled to the loaded checkpoint to avoid stale JSON mismatches.
    _labels_cache = {i: name for i, name in enumerate(class_names)}
    model = _build_model(num_classes=len(class_names))
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    _model_cache = model
    print(f"  Model loaded (val_acc={checkpoint.get('val_accuracy', 'N/A')})")
    return model


def preprocess_image(img_path):
    img = Image.open(img_path).convert('RGB')
    return _transform(img).unsqueeze(0)  # (1, 3, 224, 224)


def preprocess_image_tta(img_path):
    """Create a small TTA batch for more stable real-world predictions."""
    img = Image.open(img_path).convert('RGB')
    tensors = [t(img) for t in _tta_transforms]
    return torch.stack(tensors, dim=0)


def _check_is_leaf_image(img_path):
    """
    Check if an image likely contains a plant leaf using stricter heuristics.
    Returns (is_likely_leaf: bool, details: dict)
    """
    import numpy as np
    img = Image.open(img_path).convert('RGB').resize((160, 160))
    arr = np.array(img, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    total_pixels = arr.shape[0] * arr.shape[1]

    # 1. RGB green-dominant pixels
    green_dominant = ((g > r + 5) & (g > b + 5)).sum()
    green_ratio = green_dominant / total_pixels

    # 2. Plant-like colors in RGB (green + brown/yellow for diseased leaves)
    green_mask = (g > 40) & (g > r * 0.8) & (g > b * 0.8)
    brown_mask = (r > 80) & (g > 50) & (b < r * 0.8) & (g < r * 1.2)
    plant_color_ratio = (green_mask | brown_mask).sum() / total_pixels

    # 3. Color variance + saturation statistics
    color_std = arr.std()
    hsv = np.array(img.convert('HSV'), dtype=np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    # Skin-tone detection helps reject hands, fingers, and other non-leaf objects
    # that may still contain some green from the background.
    skin_rgb = (
        (r > 95) & (g > 40) & (b > 20) &
        (r > g) & (r > b) &
        ((np.maximum.reduce([r, g, b]) - np.minimum.reduce([r, g, b])) > 15) &
        (np.abs(r - g) > 15)
    )
    skin_hsv = (
        (h >= 0) & (h <= 35) &
        (s >= 20) & (s <= 180) &
        (v >= 40)
    )
    skin_ratio = float((skin_rgb & skin_hsv).sum() / total_pixels)

    # PIL HSV hue is [0, 255], where green is roughly [35, 95] deg => [25, 67]
    green_hue = (h >= 24) & (h <= 72) & (s >= 38) & (v >= 28)
    # Yellow/brown range often seen in infected leaves
    brown_hue = (h >= 8) & (h <= 34) & (s >= 35) & (v >= 22)
    hsv_plant_ratio = (green_hue | brown_hue).sum() / total_pixels
    sat_mean = float(s.mean())
    low_sat_ratio = float((s < 28).sum() / total_pixels)
    hue_std = float(h.std())

    # Channel correlation: natural leaf regions usually have some channel coherence,
    # while random/noise images tend to have near-zero correlation.
    r_flat = r.reshape(-1)
    g_flat = g.reshape(-1)
    b_flat = b.reshape(-1)
    rg_corr = float(np.corrcoef(r_flat, g_flat)[0, 1]) if np.std(r_flat) > 1e-6 and np.std(g_flat) > 1e-6 else 0.0
    gb_corr = float(np.corrcoef(g_flat, b_flat)[0, 1]) if np.std(g_flat) > 1e-6 and np.std(b_flat) > 1e-6 else 0.0
    rb_corr = float(np.corrcoef(r_flat, b_flat)[0, 1]) if np.std(r_flat) > 1e-6 and np.std(b_flat) > 1e-6 else 0.0
    max_channel_corr = max(rg_corr, gb_corr, rb_corr)

    # 4. Brightness gate (black/white screens)
    brightness = arr.mean()
    is_too_dark = brightness < 30
    is_too_bright = brightness > 240

    # 5. Texture/edge signal
    gray = 0.299 * r + 0.587 * g + 0.114 * b
    dx = np.abs(np.diff(gray, axis=1))
    dy = np.abs(np.diff(gray, axis=0))
    edge_density = (dx.mean() + dy.mean()) / 2

    # 6. Center-region plant presence (most user captures center the leaf)
    h0, h1 = int(arr.shape[0] * 0.25), int(arr.shape[0] * 0.75)
    w0, w1 = int(arr.shape[1] * 0.25), int(arr.shape[1] * 0.75)
    center_green = green_mask[h0:h1, w0:w1]
    center_brown = brown_mask[h0:h1, w0:w1]
    center_plant_ratio = float((center_green | center_brown).mean())

    details = {
        'green_ratio': float(green_ratio),
        'plant_color_ratio': float(plant_color_ratio),
        'hsv_plant_ratio': float(hsv_plant_ratio),
        'skin_ratio': skin_ratio,
        'color_std': float(color_std),
        'sat_mean': sat_mean,
        'low_sat_ratio': low_sat_ratio,
        'hue_std': hue_std,
        'max_channel_corr': max_channel_corr,
        'brightness': float(brightness),
        'edge_density': float(edge_density),
        'center_plant_ratio': center_plant_ratio,
    }

    # Hard rejects
    if is_too_dark or is_too_bright:
        return False, details

    if sat_mean < 24 or low_sat_ratio > 0.78:
        return False, details

    if plant_color_ratio < 0.10 and hsv_plant_ratio < 0.10:
        return False, details

    # Real leaves usually contribute at least a little green signal somewhere in the frame.
    # This rejects brown/black man-made objects such as keyboards that otherwise match the texture heuristics.
    if green_ratio < 0.035 and hsv_plant_ratio < 0.18 and plant_color_ratio < 0.70:
        return False, details

    # Hard reject for the observed keyboard/desk failure mode:
    # almost no green, but high skin-tone or strong repetitive texture response.
    if green_ratio < 0.02 and skin_ratio > 0.20:
        return False, details

    if green_ratio < 0.01 and plant_color_ratio > 0.60 and edge_density > 6.5:
        return False, details

    # Strongly reject skin-dominant photos, even if they contain a small amount of green.
    if skin_ratio > 0.08 and plant_color_ratio < 0.60:
        return False, details

    if max_channel_corr < 0.12:
        return False, details

    # Very broad hue spread is typical for random/noisy images.
    if hue_std > 62 and plant_color_ratio < 0.85:
        return False, details

    if center_plant_ratio < 0.08:
        return False, details

    if edge_density < 3.0 and plant_color_ratio < 0.45:
        return False, details

    # Strong accept patterns
    if plant_color_ratio > 0.48 and green_ratio > 0.16 and center_plant_ratio > 0.14:
        return True, details

    if plant_color_ratio > 0.24 and hsv_plant_ratio > 0.22 and edge_density > 4.3 and center_plant_ratio > 0.11:
        return True, details

    # Skin-tone photos with weak plant evidence are not leaf images.
    if skin_ratio > 0.05 and plant_color_ratio < 0.25:
        return False, details

    return False, details


def _estimate_leaf_lesion_ratio(img_path):
    """Estimate visible lesion ratio (brown/dark/purple spots) on likely leaf regions."""
    import numpy as np

    img = Image.open(img_path).convert('RGB').resize((224, 224))
    arr = np.array(img, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    hsv = np.array(img.convert('HSV'), dtype=np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

    green_leaf = (g > 35) & (g > r * 0.72) & (g > b * 0.72)
    brown_lesion = (r > 75) & (g > 35) & (g < 170) & (b < 120) & (r > g * 0.95)
    dark_lesion = (v < 95) & (s > 40) & (r > g * 0.70)
    purple_lesion = (r > 80) & (b > 70) & (g < 130) & (r > b * 0.80)

    leaf_mask = green_leaf | brown_lesion | purple_lesion
    lesion_mask = brown_lesion | dark_lesion | purple_lesion

    leaf_pixels = int(leaf_mask.sum())
    if leaf_pixels <= 0:
        return 0.0

    return float(lesion_mask.sum() / max(leaf_pixels, 1))


@torch.no_grad()
def predict_disease(model, img_path, class_labels=None, top_k=None, use_tta=True):
    if class_labels is None:
        class_labels = load_class_labels()

    if use_tta:
        tta_batch = preprocess_image_tta(img_path)
        logits = model(tta_batch)
        # Average logits across augmented views before softmax for smoother probabilities.
        logits = logits.mean(dim=0, keepdim=True)
        probs = torch.softmax(logits, dim=1)[0]
    else:
        tensor = preprocess_image(img_path)
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1)[0]

    predicted_idx = int(probs.argmax())
    predicted_class = class_labels.get(predicted_idx, f'class_{predicted_idx}')
    confidence = float(probs[predicted_idx])

    sorted_indices = torch.argsort(probs, descending=True)
    top1_idx = int(sorted_indices[0])
    top2_idx = int(sorted_indices[1]) if len(sorted_indices) > 1 else top1_idx
    top1_label = class_labels.get(top1_idx, f'class_{top1_idx}')
    top2_label = class_labels.get(top2_idx, f'class_{top2_idx}')
    top1_prob = float(probs[top1_idx])
    top2_prob = float(probs[top2_idx])

    all_predictions = {}
    for idx in range(len(probs)):
        label = class_labels.get(idx, f'class_{idx}')
        all_predictions[label] = float(probs[idx])

    all_predictions = dict(
        sorted(all_predictions.items(), key=lambda x: x[1], reverse=True)
    )
    if top_k is not None:
        all_predictions = dict(list(all_predictions.items())[:top_k])

    lesion_ratio = _estimate_leaf_lesion_ratio(img_path)

    # --- Leaf validation ---
    # Step 1: Color/texture heuristic
    is_likely_leaf, leaf_details = _check_is_leaf_image(img_path)

    # Step 2: Confidence + entropy check
    import math
    entropy = -sum(p * math.log(p + 1e-10) for p in probs.tolist())
    max_entropy = math.log(len(probs))
    normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0

    # Reject if heuristic says not a leaf (model can be confidently wrong on non-leaf images)
    not_a_leaf = False
    if not is_likely_leaf:
        not_a_leaf = True
    elif confidence < 0.35 and normalized_entropy > 0.90:
        # Even with plant-like colors, if model is very unsure, reject
        not_a_leaf = True

    # Extra guard: random non-plant images are often misclassified as "Healthy".
    # Require stronger leaf evidence before accepting a healthy prediction.
    if predicted_class.lower() == 'healthy':
        plant_ratio = leaf_details.get('plant_color_ratio', 0.0)
        hsv_ratio = leaf_details.get('hsv_plant_ratio', 0.0)
        center_ratio = leaf_details.get('center_plant_ratio', 0.0)
        if confidence < 0.88 and (plant_ratio < 0.30 or hsv_ratio < 0.26 or center_ratio < 0.12):
            not_a_leaf = True

    if not_a_leaf:
        return {
            'disease': 'Not a Leaf',
            'confidence': confidence,
            'all_predictions': all_predictions,
            'is_healthy': False,
            'is_leaf': False,
            'severity': 'none',
            'category': 'unknown',
            'message': 'The uploaded image does not appear to be a plant leaf. Please upload a clear image of a plant leaf for accurate disease detection.',
        }

    # Healthy safeguard: avoid confident-looking false healthy calls when lesions are visible
    # or when the runner-up disease class is close.
    if top1_label.lower() == 'healthy':
        margin = top1_prob - top2_prob
        top2_is_disease = top2_label.lower() != 'healthy'
        if top2_is_disease and (
            top1_prob < 0.70
            or (top1_prob < 0.86 and top2_prob > 0.20)
            or (lesion_ratio > 0.055 and top1_prob < 0.93)
            or margin < 0.18
        ):
            return {
                'disease': f'Uncertain (possible {top2_label})',
                'confidence': top1_prob,
                'all_predictions': all_predictions,
                'is_healthy': False,
                'is_leaf': True,
                'severity': 'medium',
                'category': 'uncertain',
                'note': (
                    f'Healthy prediction is not definitive (healthy={top1_prob:.1%}, '
                    f'{top2_label}={top2_prob:.1%}, lesion_ratio={lesion_ratio:.1%}). '
                    f'Please retake a close image of the affected spots and both leaf sides.'
                ),
            }

    # Ambiguity guard: if Healthy is predicted with moderate confidence and a close second class,
    # do not return a definitive healthy diagnosis.
    if top1_label.lower() == 'healthy':
        margin = top1_prob - top2_prob
        if top1_prob < 0.92 and margin < 0.30:
            return {
                'disease': f'Uncertain (possible {top2_label})',
                'confidence': top1_prob,
                'all_predictions': all_predictions,
                'is_healthy': False,
                'is_leaf': True,
                'severity': 'medium',
                'category': 'uncertain',
                'note': (
                    f'Model confidence is moderate ({top1_prob:.1%}) and {top2_label} is also likely '
                    f'({top2_prob:.1%}). Please retake a close, clear leaf photo from both sides.'
                ),
            }

    disease_lower = predicted_class.lower()

    if disease_lower == 'healthy':
        severity = 'none'
    elif confidence >= 0.9:
        severity = 'high'
    elif confidence >= 0.7:
        severity = 'medium'
    else:
        severity = 'low'

    return {
        'disease': predicted_class,
        'confidence': confidence,
        'all_predictions': all_predictions,
        'is_healthy': disease_lower == 'healthy',
        'is_leaf': True,
        'severity': severity,
        'category': disease_lower,
    }


def predict_batch(model, image_paths, class_labels=None):
    results = []
    for img_path in image_paths:
        try:
            result = predict_disease(model, img_path, class_labels)
            result['image_path'] = img_path
            result['status'] = 'success'
            results.append(result)
        except Exception as e:
            results.append({
                'image_path': img_path,
                'status': 'error',
                'error': str(e),
            })
    return results


def get_treatment_recommendations(disease, severity='medium'):
    """
    Get treatment recommendations based on disease type.
    
    Args:
        disease: Detected disease type
        severity: Severity level (low/medium/high)
        
    Returns:
        List of treatment steps
    """
    treatments = {
        'bacteria': {
            'low': [
                'Remove affected leaves immediately',
                'Improve air circulation around plants',
                'Avoid overhead watering'
            ],
            'medium': [
                'Apply copper-based bactericide',
                'Remove and destroy infected plant parts',
                'Disinfect gardening tools',
                'Ensure proper spacing between plants'
            ],
            'high': [
                'Apply systemic bactericide immediately',
                'Quarantine infected plants',
                'Remove severely infected plants to prevent spread',
                'Treat surrounding plants preventively',
                'Consider soil treatment if infection persists'
            ]
        },
        'fungi': {
            'low': [
                'Reduce humidity around plants',
                'Remove affected leaves',
                'Apply neem oil spray'
            ],
            'medium': [
                'Apply fungicide (chlorothalonil or copper-based)',
                'Remove infected plant debris',
                'Improve drainage and air circulation',
                'Water at soil level, avoid wet foliage'
            ],
            'high': [
                'Apply systemic fungicide immediately',
                'Remove and destroy all infected plant material',
                'Treat soil with fungicide',
                'Replace heavily infected plants',
                'Implement preventive fungicide schedule'
            ]
        },
        'virus': {
            'low': [
                'Monitor plants for symptom progression',
                'Remove and destroy mildly infected leaves',
                'Control insect vectors (aphids, whiteflies, thrips)'
            ],
            'medium': [
                'Remove and destroy infected plants to prevent spread',
                'Apply insecticide to control virus-carrying vectors',
                'Disinfect tools between plants with 10% bleach solution',
                'Use reflective mulches to repel insect vectors'
            ],
            'high': [
                'Immediately remove and burn all infected plants',
                'Apply systemic insecticide against vectors',
                'Quarantine area and inspect neighboring plants',
                'Plant virus-resistant varieties in future',
                'Implement strict sanitation protocols'
            ]
        },
        'pests': {
            'low': [
                'Inspect plants regularly',
                'Use insecticidal soap spray',
                'Introduce beneficial insects'
            ],
            'medium': [
                'Apply neem oil or pyrethrin-based insecticide',
                'Remove heavily infested leaves',
                'Set up sticky traps',
                'Check for pest eggs and remove them'
            ],
            'high': [
                'Apply systemic insecticide',
                'Remove severely damaged plants',
                'Treat entire garden area',
                'Consider professional pest control',
                'Implement integrated pest management (IPM)'
            ]
        },
        'healthy': {
            'low': ['Continue regular care and monitoring'],
            'medium': ['Plant is healthy - maintain good practices'],
            'high': ['Excellent plant health - keep up the good work!']
        }
    }
    
    disease_key = disease.lower()
    if disease_key in treatments:
        return treatments[disease_key].get(severity, treatments[disease_key]['medium'])
    return ['Consult a plant disease specialist for specific treatment']


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Predict plant disease from image')
    parser.add_argument('image_path', type=str, help='Path to plant image')
    parser.add_argument('--model', type=str, default=None, 
                        help='Path to trained model (.h5 file)')
    parser.add_argument('--verbose', action='store_true',
                        help='Show detailed output')
    
    args = parser.parse_args()
    
    # Load model and predict
    model = load_disease_model(args.model)
    result = predict_disease(model, args.image_path)
    
    # Display results
    print("\n" + "=" * 50)
    print("PLANT DISEASE DETECTION RESULT")
    print("=" * 50)
    print(f"\nImage: {args.image_path}")
    print(f"\nPrediction: {result['disease'].upper()}")
    print(f"Confidence: {result['confidence']:.1%}")
    print(f"Severity: {result['severity'].upper()}")
    print(f"Status: {'HEALTHY' if result['is_healthy'] else 'DISEASED'}")
    
    if args.verbose:
        print("\nAll Predictions:")
        for label, prob in result['all_predictions'].items():
            bar = '█' * int(prob * 20)
            print(f"  {label:12} {prob:6.1%} {bar}")
    
    # Show treatment recommendations
    if not result['is_healthy']:
        print("\nRecommended Treatment:")
        treatments = get_treatment_recommendations(
            result['disease'], 
            result['severity']
        )
        for i, treatment in enumerate(treatments, 1):
            print(f"  {i}. {treatment}")
    
    print("\n" + "=" * 50)
