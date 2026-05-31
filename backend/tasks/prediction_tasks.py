# Prediction Tasks for Celery

import os
import sys
import json
from .celery_app import celery_app

# Add model directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'model'))


@celery_app.task(bind=True, name='tasks.predict_disease')
def predict_disease_async(self, image_path, user_id=None):
    """
    Async task for plant disease prediction.
    
    Args:
        image_path: Path to the uploaded image
        user_id: Optional user ID for history tracking
    
    Returns:
        Dictionary with prediction results
    """
    try:
        self.update_state(state='PROCESSING', meta={'status': 'Loading model...'})
        
        from predict import load_disease_model, predict_disease
        
        model_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'model', 'plant_disease_model.pth'
        )
        
        self.update_state(state='PROCESSING', meta={'status': 'Running prediction...'})
        
        model = load_disease_model(model_path if os.path.exists(model_path) else None)
        result = predict_disease(model, image_path)
        
        # Load remedies if disease detected
        if result['disease'].lower() != 'healthy':
            remedies_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'utils', 'remedies.json'
            )
            with open(remedies_path, 'r') as f:
                remedies = json.load(f)
            result['remedies'] = remedies.get(result['disease'].lower(), [])
        
        # Save to prediction history if user_id provided
        if user_id:
            from models.user import PredictionHistory
            PredictionHistory.create(
                user_id=user_id,
                image_filename=os.path.basename(image_path),
                prediction_type='disease',
                predicted_class=result['disease'],
                confidence=result['confidence'],
                all_predictions=result['all_predictions'],
                task_id=self.request.id,
                status='completed'
            )
        
        return {
            'status': 'completed',
            'result': result,
            'task_id': self.request.id
        }
        
    except Exception as e:
        self.update_state(state='FAILURE', meta={'error': str(e)})
        return {
            'status': 'failed',
            'error': str(e),
            'task_id': self.request.id
        }
    finally:
        # Clean up uploaded file
        if os.path.exists(image_path):
            os.remove(image_path)


@celery_app.task(bind=True, name='tasks.predict_compound')
def predict_compound_async(self, image_path, user_id=None):
    """
    Async task for natural drug compound classification.
    
    Args:
        image_path: Path to the uploaded image
        user_id: Optional user ID for history tracking
    
    Returns:
        Dictionary with classification results
    """
    try:
        self.update_state(state='PROCESSING', meta={'status': 'Loading compound classifier...'})
        
        # TODO: Implement compound classification model
        # Placeholder for compound classification logic
        
        # For now, return a placeholder
        result = {
            'compound_type': 'plant_derived',
            'classification': 'alkaloid',
            'confidence': 0.85,
            'source': 'plant',
            'potential_applications': [
                'Antimicrobial',
                'Anti-inflammatory'
            ]
        }
        
        if user_id:
            from models.user import PredictionHistory
            PredictionHistory.create(
                user_id=user_id,
                image_filename=os.path.basename(image_path),
                prediction_type='compound',
                predicted_class=result['classification'],
                confidence=result['confidence'],
                all_predictions=result,
                task_id=self.request.id,
                status='completed'
            )
        
        return {
            'status': 'completed',
            'result': result,
            'task_id': self.request.id
        }
        
    except Exception as e:
        self.update_state(state='FAILURE', meta={'error': str(e)})
        return {
            'status': 'failed',
            'error': str(e),
            'task_id': self.request.id
        }
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)


@celery_app.task(name='tasks.get_task_status')
def get_task_status(task_id):
    """Get the status of a prediction task."""
    task = celery_app.AsyncResult(task_id)
    return {
        'task_id': task_id,
        'status': task.status,
        'result': task.result if task.ready() else None
    }
