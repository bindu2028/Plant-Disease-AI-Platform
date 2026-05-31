# Prediction Routes

from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
import os
import uuid
import json
import tempfile

from tasks.prediction_tasks import predict_disease_async, predict_compound_async
from models.user import PredictionHistory, User

prediction_bp = Blueprint('prediction', __name__, url_prefix='/api/predict')


def _app_root():
    """Backend app root inside runtime container/workdir."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def _project_root():
    """Best-effort project root across local and container layouts."""
    app_root = _app_root()
    parent_root = os.path.abspath(os.path.join(app_root, '..'))

    # Docker layout: backend runs from /app and model is mounted at /app/model.
    if os.path.isdir(os.path.join(app_root, 'model')):
        return app_root

    # Local layout: backend lives in <repo>/backend and model is in <repo>/model.
    if os.path.isdir(os.path.join(parent_root, 'model')):
        return parent_root

    return parent_root


def _model_dir():
    return os.path.join(_project_root(), 'model')


def _upload_candidates():
    configured = current_app.config.get('UPLOAD_FOLDER', 'uploads')
    return [
        os.path.abspath(configured),
        os.path.join(tempfile.gettempdir(), 'plant-uploads'),
        os.path.join(_app_root(), 'uploads'),
        os.path.join(_project_root(), 'uploads'),
    ]


def allowed_file(filename):
    """Check if file extension is allowed."""
    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def save_uploaded_file(file):
    """Save uploaded file and return the path."""
    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    
    # Generate unique filename
    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(upload_folder, filename)

    try:
        file.save(filepath)
    except PermissionError:
        # Docker bind/named volumes can be non-writable for non-root users.
        fallback_folder = os.path.join(tempfile.gettempdir(), 'plant-uploads')
        os.makedirs(fallback_folder, exist_ok=True)
        current_app.logger.warning(
            'Upload folder %s not writable. Falling back to %s',
            upload_folder,
            fallback_folder,
        )
        current_app.config['UPLOAD_FOLDER'] = fallback_folder
        filepath = os.path.join(fallback_folder, filename)
        file.save(filepath)

    return filepath


@prediction_bp.route('/disease', methods=['POST'])
def predict_disease():
    """
    Predict plant disease from uploaded image.
    Uses async task queue for processing.
    """
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Use: png, jpg, jpeg, gif'}), 400
    
    # Support dev mode without JWT: in DEV_MODE, use a dummy user id
    if current_app.config.get('DEV_MODE', False):
        user_id = 'dev-user'
    else:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        filepath = save_uploaded_file(file)
        
        # Queue async task
        task = predict_disease_async.delay(filepath, user_id)
        
        return jsonify({
            'message': 'Prediction task queued',
            'task_id': task.id,
            'status': 'pending'
        }), 202
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@prediction_bp.route('/disease/sync', methods=['POST'])
def predict_disease_sync():
    """
    Synchronous disease prediction (for quick results).
    Use this for smaller images or when immediate response is needed.
    """
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    if current_app.config.get('DEV_MODE', False):
        user_id = 'dev-user'
    else:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        filepath = save_uploaded_file(file)
        
        result = None
        
        # Load trained PyTorch model
        try:
            import sys
            model_dir = _model_dir()
            if model_dir not in sys.path:
                sys.path.insert(0, model_dir)
            from predict import load_disease_model, predict_disease as do_predict, get_treatment_recommendations
            model = load_disease_model()
            result = do_predict(model, filepath)

            # Handle non-leaf images
            if not result.get('is_leaf', True):
                os.remove(filepath)
                return jsonify({
                    'status': 'rejected',
                    'error': result.get('message', 'This does not appear to be a plant leaf.'),
                    'result': result,
                }), 400

            # Attach treatment
            if not result.get('is_healthy'):
                result['treatment'] = get_treatment_recommendations(
                    result['disease'], result.get('severity', 'medium')
                )
            else:
                result['treatment'] = ['Plant is healthy - maintain good practices']
        except Exception as model_err:
            current_app.logger.exception('Model prediction failed: %s', model_err)
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({
                'error': 'Model is unavailable for reliable prediction. Please ensure model/plant_disease_model.pth and model/class_labels.json are present and restart backend.',
                'details': str(model_err),
            }), 503
        
        # Add remedies
        disease_key = result.get('disease', 'healthy').lower()
        if disease_key != 'healthy':
            remedies_path = os.path.join(_project_root(), 'utils', 'remedies.json')
            if os.path.exists(remedies_path):
                with open(remedies_path, 'r') as f:
                    remedies = json.load(f)
                result['remedies'] = remedies.get(disease_key, [])
        
        # Save to history (store the UUID filename so we can serve the image)
        saved_filename = os.path.basename(filepath)
        prediction = PredictionHistory.create(
            user_id=user_id,
            image_filename=saved_filename,
            prediction_type='disease',
            predicted_class=result['disease'],
            confidence=result['confidence'],
            all_predictions=result.get('all_predictions', {}),
            status='completed',
            severity=result.get('severity', 'none'),
            treatment=result.get('treatment', []),
            is_healthy=result.get('is_healthy', False),
            note=result.get('note', ''),
            category=result.get('category', ''),
        )
        
        return jsonify({
            'status': 'completed',
            'result': result,
            'prediction_id': prediction.id
        }), 200
        
    except Exception as e:
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500


@prediction_bp.route('/images/<filename>', methods=['GET'])
def serve_upload(filename):
    """Serve an uploaded image by its saved filename."""
    for folder in _upload_candidates():
        file_path = os.path.join(folder, filename)
        if os.path.exists(file_path):
            return send_from_directory(folder, filename)
    return jsonify({'error': 'Image not found'}), 404


def _analyze_image_heuristic(filepath):
    """
    Analyze plant image using color/texture heuristics when no ML model is available.
    Uses green ratio, brown spots, and color distribution to estimate disease class.
    """
    from PIL import Image
    import numpy as np

    img = Image.open(filepath).convert('RGB').resize((224, 224))
    pixels = np.array(img, dtype=np.float32)

    r, g, b = pixels[:,:,0], pixels[:,:,1], pixels[:,:,2]
    total = r + g + b + 1e-6

    # Color ratios
    green_ratio = float(np.mean(g / total))
    red_ratio = float(np.mean(r / total))
    brown_mask = (r > 100) & (g > 60) & (g < 140) & (b < 100)
    brown_ratio = float(np.mean(brown_mask))
    yellow_mask = (r > 150) & (g > 150) & (b < 100)
    yellow_ratio = float(np.mean(yellow_mask))
    dark_mask = (r < 60) & (g < 60) & (b < 60)
    dark_ratio = float(np.mean(dark_mask))

    # Score each class
    scores = {
        'Healthy': 0.0,
        'Bacteria': 0.0,
        'Fungi': 0.0,
        'Virus': 0.0,
        'Pests': 0.0,
    }

    # High green = likely healthy
    scores['Healthy'] += green_ratio * 3.0
    # Brown spots suggest bacteria
    scores['Bacteria'] += brown_ratio * 4.0 + red_ratio * 0.5
    # Dark patches suggest fungi
    scores['Fungi'] += dark_ratio * 3.5 + brown_ratio * 1.5
    # Yellow/mosaic patterns suggest virus
    scores['Virus'] += yellow_ratio * 4.0
    # Irregular damage, holes suggest pests
    scores['Pests'] += (1 - green_ratio) * 0.8 + dark_ratio * 1.0

    # Normalize to probabilities
    total_score = sum(scores.values()) + 1e-6
    probs = {k: round(v / total_score, 4) for k, v in scores.items()}

    predicted_class = max(probs, key=probs.get)
    confidence = probs[predicted_class]

    # Build treatment recommendations
    treatments = {
        'bacteria': {'low': ['Monitor plant health'], 'medium': ['Apply copper-based fungicide', 'Remove infected leaves'], 'high': ['Apply streptomycin spray', 'Quarantine plant']},
        'fungi': {'low': ['Improve air circulation'], 'medium': ['Apply neem oil treatment', 'Remove affected areas'], 'high': ['Apply systemic fungicide', 'Prune heavily']},
        'virus': {'low': ['Monitor for spread'], 'medium': ['Remove infected plants', 'Control insect vectors'], 'high': ['Destroy infected plants', 'Disinfect tools']},
        'pests': {'low': ['Apply insecticidal soap'], 'medium': ['Apply neem oil', 'Introduce beneficial insects'], 'high': ['Apply pyrethrin spray', 'Use Bt treatment']},
    }

    disease_lower = predicted_class.lower()
    severity = 'high' if confidence > 0.6 else ('medium' if confidence > 0.35 else 'low')
    treatment = treatments.get(disease_lower, {}).get(severity, []) if disease_lower != 'healthy' else []

    return {
        'disease': predicted_class,
        'confidence': confidence,
        'category': disease_lower,
        'is_healthy': disease_lower == 'healthy',
        'all_predictions': probs,
        'treatment': treatment,
        'severity': severity if disease_lower != 'healthy' else 'none',
        'note': 'Analysis based on image color heuristics. For best results, train the ML model.'
    }


def _load_compound_database():
    db_path = os.path.join(_model_dir(), 'compound_classifier', 'compound_database.json')
    if not os.path.exists(db_path):
        return {}
    with open(db_path, 'r', encoding='utf-8') as f:
        return json.load(f).get('compounds', {})


def _analyze_compound_heuristic(filepath):
    """Run a synchronous heuristic compound analysis for plant images."""
    from PIL import Image
    import numpy as np
    import sys

    model_dir = _model_dir()
    if model_dir not in sys.path:
        sys.path.insert(0, model_dir)

    try:
        from predict import _check_is_leaf_image
        is_leaf, leaf_details = _check_is_leaf_image(filepath)
    except Exception:
        is_leaf, leaf_details = True, {}

    if not is_leaf:
        return {
            'compound_type': 'unknown',
            'classification': 'not_a_plant',
            'confidence': 0.0,
            'source': 'unknown',
            'is_leaf': False,
            'all_predictions': {},
            'message': 'The uploaded image does not appear to be a plant image. Please upload a clear plant or plant-part image for compound classification.',
        }

    img = Image.open(filepath).convert('RGB').resize((224, 224))
    pixels = np.array(img, dtype=np.float32)
    r, g, b = pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]
    total = r + g + b + 1e-6

    green_ratio = float(np.mean(g / total))
    red_ratio = float(np.mean(r / total))
    blue_ratio = float(np.mean(b / total))
    brightness = float(pixels.mean() / 255.0)

    hsv = np.array(img.convert('HSV'), dtype=np.float32)
    sat = hsv[:, :, 1] / 255.0
    sat_mean = float(sat.mean())

    class_scores = {
        'alkaloid': 0.32 + red_ratio * 1.2 + (1.0 - brightness) * 0.25,
        'terpenoid': 0.34 + green_ratio * 1.4 + sat_mean * 0.35,
        'flavonoid': 0.28 + brightness * 0.45 + green_ratio * 0.55 + blue_ratio * 0.15,
        'glycoside': 0.22 + brightness * 0.55 + red_ratio * 0.30,
    }

    total_score = sum(class_scores.values()) + 1e-6
    all_predictions = {
        name: float(score / total_score)
        for name, score in sorted(class_scores.items(), key=lambda item: item[1], reverse=True)
    }

    classification = max(all_predictions, key=all_predictions.get)
    confidence = all_predictions[classification]

    db = _load_compound_database().get('plant', {})
    compounds = db.get(f'{classification}s', []) if classification != 'glycoside' else db.get('glycosides', [])
    top_compounds = [item['name'] for item in compounds[:3]]

    applications = []
    for item in compounds[:3]:
        for bioactivity in item.get('bioactivity', []):
            label = str(bioactivity).replace('_', ' ').title()
            if label not in applications:
                applications.append(label)

    return {
        'compound_type': classification,
        'classification': classification,
        'confidence': confidence,
        'source': 'plant',
        'is_leaf': True,
        'all_predictions': all_predictions,
        'potential_applications': applications[:5] or ['Natural product research'],
        'top_compounds': top_compounds,
        'category': classification,
        'note': f"Heuristic compound analysis for plant material. Leaf evidence score: {leaf_details.get('plant_color_ratio', 0):.2f}.",
    }


@prediction_bp.route('/compound', methods=['POST'])
def predict_compound():
    """
    Classify likely plant-derived compound type from uploaded image.
    Returns a synchronous result so the web UI can render immediately.
    """
    # determine user identity early so it's available for both SMILES and image flows
    if current_app.config.get('DEV_MODE', False):
        user_id = 'dev-user'
    else:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({'error': 'Unauthorized'}), 401

    # If caller sent JSON with a SMILES string, handle that first (works in DEV_MODE and normal mode)
    if request.is_json:
        body = request.get_json(silent=True) or {}
        smiles = body.get('smiles')
        if smiles:
            try:
                import sys
                model_dir = _model_dir()
                if model_dir not in sys.path:
                    sys.path.insert(0, model_dir)
                from infer_smiles import predict_smiles
                pred_idx, classes, probs = predict_smiles(smiles)
                label = classes[pred_idx]
                src_map = {0: 'plant', 1: 'fungi', 2: 'bacteria'}
                source = src_map.get(pred_idx, 'unknown')
                result = {
                    'compound_type': 'unknown',
                    'classification': source,
                    'confidence': max(probs) if probs else None,
                    'source': source,
                    'is_leaf': True,
                    'all_predictions': {str(classes[i]): float(probs[i]) for i in range(len(classes))} if probs else {},
                }
                # Save history (skip DB writes in DEV_MODE)
                if current_app.config.get('DEV_MODE', False):
                    prediction_id = None
                else:
                    saved_filename = None
                    prediction = PredictionHistory.create(
                        user_id=user_id,
                        image_filename=saved_filename or '',
                        prediction_type='compound',
                        predicted_class=result['classification'],
                        confidence=result.get('confidence', 0.0),
                        all_predictions=result.get('all_predictions', {}),
                        status='completed',
                        note='SMILES-based compound classification',
                        category=result.get('classification', ''),
                    )
                    prediction_id = prediction.id
                return jsonify({'status': 'completed', 'result': result, 'prediction_id': prediction_id}), 200
            except Exception as ex:
                current_app.logger.exception('SMILES classifier failed: %s', ex)
                return jsonify({'error': 'SMILES classifier unavailable', 'details': str(ex)}), 503

    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400
    
    if current_app.config.get('DEV_MODE', False):
        user_id = 'dev-user'
    else:
        user_id = get_jwt_identity()
        if not user_id:
            return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        # If the caller provided a SMILES string in JSON, run the SMILES classifier.
        if request.is_json:
            body = request.get_json(silent=True) or {}
            smiles = body.get('smiles')
            if smiles:
                try:
                    import sys
                    model_dir = _model_dir()
                    if model_dir not in sys.path:
                        sys.path.insert(0, model_dir)
                    from infer_smiles import predict_smiles, predict_proba_smiles
                    pred_idx, classes, probs = predict_smiles(smiles)
                    label = classes[pred_idx]
                    # Map numeric labels (0/1/2) to human-readable sources used earlier
                    src_map = {0: 'plant', 1: 'fungi', 2: 'bacteria'}
                    source = src_map.get(pred_idx, 'unknown')
                    result = {
                        'compound_type': 'unknown',
                        'classification': source,
                        'confidence': max(probs) if probs else None,
                        'source': source,
                        'is_leaf': True,
                        'all_predictions': {str(classes[i]): float(probs[i]) for i in range(len(classes))} if probs else {},
                    }
                    saved_filename = None
                    prediction = PredictionHistory.create(
                        user_id=user_id,
                        image_filename=saved_filename or '',
                        prediction_type='compound',
                        predicted_class=result['classification'],
                        confidence=result.get('confidence', 0.0),
                        all_predictions=result.get('all_predictions', {}),
                        status='completed',
                        note='SMILES-based compound classification',
                        category=result.get('classification', ''),
                    )

                    return jsonify({'status': 'completed', 'result': result, 'prediction_id': prediction.id}), 200
                except Exception as ex:
                    current_app.logger.exception('SMILES classifier failed: %s', ex)
                    return jsonify({'error': 'SMILES classifier unavailable', 'details': str(ex)}), 503

        filepath = save_uploaded_file(file)

        result = _analyze_compound_heuristic(filepath)

        if not result.get('is_leaf', True):
            os.remove(filepath)
            return jsonify({
                'status': 'rejected',
                'error': result.get('message', 'This does not appear to be a plant image.'),
                'result': result,
            }), 400

        saved_filename = os.path.basename(filepath)
        if current_app.config.get('DEV_MODE', False):
            prediction_id = None
        else:
            prediction = PredictionHistory.create(
                user_id=user_id,
                image_filename=saved_filename,
                prediction_type='compound',
                predicted_class=result['classification'],
                confidence=result['confidence'],
                all_predictions=result.get('all_predictions', {}),
                status='completed',
                note=result.get('note', ''),
                category=result.get('category', ''),
            )
            prediction_id = prediction.id

        return jsonify({
            'status': 'completed',
            'result': result,
            'prediction_id': prediction_id,
        }), 200
        
    except Exception as e:
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500



# NOTE: Dev-only unprotected endpoint removed. Use `tools/local_smiles_api.py`
# for quick local testing or call the protected `/api/predict/compound` route
# with a valid access token. Leaving an unprotected prediction endpoint in
# the production backend would be a security risk.


@prediction_bp.route('/history', methods=['GET'])
@jwt_required()
def get_prediction_history():
    """Get prediction history for current user."""
    user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    prediction_type = request.args.get('type')  # 'disease' or 'compound'
    
    items, total, pages = PredictionHistory.find_by_user(
        user_id, prediction_type=prediction_type, page=page, per_page=per_page
    )
    
    return jsonify({
        'predictions': [p.to_dict() for p in items],
        'total': total,
        'pages': pages,
        'current_page': page,
        'per_page': per_page
    }), 200


@prediction_bp.route('/history/<prediction_id>', methods=['GET'])
@prediction_bp.route('/result/<prediction_id>', methods=['GET'])
@jwt_required()
def get_prediction_detail(prediction_id):
    """Get specific prediction details."""
    user_id = get_jwt_identity()
    
    prediction = PredictionHistory.find_by_id(prediction_id, user_id=user_id)
    
    if not prediction:
        return jsonify({'error': 'Prediction not found'}), 404
    
    return jsonify({'prediction': prediction.to_dict()}), 200
