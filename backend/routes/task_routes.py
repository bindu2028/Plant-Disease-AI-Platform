# Task Status Routes

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from celery.result import AsyncResult

from tasks.celery_app import celery_app

task_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')


@task_bp.route('/status/<task_id>', methods=['GET'])
@jwt_required()
def get_task_status(task_id):
    """
    Get the status of an async task.
    
    Returns:
        - PENDING: Task is waiting to be executed
        - STARTED: Task has started
        - PROCESSING: Task is being processed
        - SUCCESS: Task completed successfully
        - FAILURE: Task failed
    """
    task = AsyncResult(task_id, app=celery_app)
    
    response = {
        'task_id': task_id,
        'status': task.status,
    }
    
    if task.ready():
        if task.successful():
            response['result'] = task.result
        else:
            response['error'] = str(task.result)
    elif task.status == 'PROCESSING':
        response['meta'] = task.info
    
    return jsonify(response), 200


@task_bp.route('/result/<task_id>', methods=['GET'])
@jwt_required()
def get_task_result(task_id):
    """
    Get the result of a completed task.
    Waits briefly for the task if it's still processing.
    """
    task = AsyncResult(task_id, app=celery_app)
    
    if not task.ready():
        return jsonify({
            'task_id': task_id,
            'status': task.status,
            'message': 'Task is still processing'
        }), 202
    
    if task.successful():
        return jsonify({
            'task_id': task_id,
            'status': 'SUCCESS',
            'result': task.result
        }), 200
    else:
        return jsonify({
            'task_id': task_id,
            'status': 'FAILURE',
            'error': str(task.result)
        }), 500


@task_bp.route('/cancel/<task_id>', methods=['POST'])
@jwt_required()
def cancel_task(task_id):
    """Cancel a pending or processing task."""
    task = AsyncResult(task_id, app=celery_app)
    
    if task.ready():
        return jsonify({
            'message': 'Task has already completed',
            'task_id': task_id,
            'status': task.status
        }), 400
    
    task.revoke(terminate=True)
    
    return jsonify({
        'message': 'Task cancellation requested',
        'task_id': task_id
    }), 200
