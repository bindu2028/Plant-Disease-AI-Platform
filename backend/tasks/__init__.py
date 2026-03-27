from .celery_app import celery_app, init_celery
from .prediction_tasks import predict_disease_async, predict_compound_async

__all__ = ['celery_app', 'init_celery', 'predict_disease_async', 'predict_compound_async']
