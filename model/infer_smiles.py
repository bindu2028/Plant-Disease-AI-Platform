"""Inference helper for SMILES-based compound classifier.

Looks for models in this order:
 - `smiles_baseline_best.joblib` (tuned)
 - `smiles_baseline.joblib` (full non-incremental)
 - `smiles_baseline_incr.joblib` (incremental fallback)

Exposes `predict_smiles` and `predict_proba_smiles`.
"""
from pathlib import Path
import joblib
import numpy as np


MODEL_DIR = Path(__file__).resolve().parents[0]
PREFERRED_FILES = [
    MODEL_DIR / 'smiles_baseline_best.joblib',
    MODEL_DIR / 'smiles_baseline.joblib',
    MODEL_DIR / 'smiles_baseline_incr.joblib',
]

_MODEL_PATH = None
_MODEL = None


def _find_model_path():
    for p in PREFERRED_FILES:
        if p.exists():
            return p
    return None


def _load():
    global _MODEL, _MODEL_PATH
    if _MODEL is None:
        _MODEL_PATH = _find_model_path()
        if _MODEL_PATH is None:
            raise FileNotFoundError('No SMILES baseline model found in model/ (expected smiles_baseline_best.joblib or smiles_baseline.joblib)')
        d = joblib.load(_MODEL_PATH)
        # support both pipelines saved under key 'pipeline' or 'vectorizer' / 'classifier'
        if isinstance(d, dict) and 'pipeline' in d:
            _MODEL = d
        else:
            # If a pipeline was saved directly, wrap it for compatibility
            if isinstance(d, dict) and 'vectorizer' in d and 'classifier' in d:
                _MODEL = d
            else:
                # assume sklearn estimator or pipeline was saved directly
                _MODEL = {'pipeline': d, 'classes': np.array(d.named_steps['clf'].classes_) if hasattr(d, 'named_steps') and 'clf' in d.named_steps else d.get('classes', None)}
    return _MODEL


def _get_pipeline_and_classes():
    m = _load()
    if 'pipeline' in m:
        pipeline = m['pipeline']
        classes = m.get('classes') if m.get('classes') is not None else (np.array(pipeline.named_steps['clf'].classes_) if hasattr(pipeline, 'named_steps') and 'clf' in pipeline.named_steps else None)
        return pipeline, classes
    # fallback
    vec = m.get('vectorizer')
    clf = m.get('classifier')
    classes = m.get('classes')
    return (vec, clf), classes


def predict_smiles(smiles: str):
    """Return predicted class index, label list, and optional probabilities."""
    pipeline, classes = _get_pipeline_and_classes()
    # pipeline may be a sklearn Pipeline or a (vec, clf) tuple
    if hasattr(pipeline, 'predict'):
        pred = pipeline.predict([smiles])[0]
        proba = None
        try:
            proba = pipeline.predict_proba([smiles])[0]
        except Exception:
            proba = None
    else:
        vec, clf = pipeline
        X = vec.transform([smiles])
        pred = clf.predict(X)[0]
        proba = None
        try:
            proba = clf.predict_proba(X)[0]
        except Exception:
            proba = None
    classes_list = classes.tolist() if isinstance(classes, (list, np.ndarray)) else [str(c) for c in classes] if classes is not None else None
    return int(pred), classes_list, proba.tolist() if proba is not None else None


def predict_proba_smiles(smiles: str):
    pipeline, _ = _get_pipeline_and_classes()
    if hasattr(pipeline, 'predict_proba'):
        return pipeline.predict_proba([smiles])[0].tolist()
    else:
        vec, clf = pipeline
        try:
            return clf.predict_proba(vec.transform([smiles]))[0].tolist()
        except Exception:
            return None
