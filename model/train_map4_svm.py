#!/usr/bin/env python3
"""Train a fast MAP4+SVM baseline on the precomputed MAP4 fingerprints.

Usage:
  python model/train_map4_svm.py --data PATH/TO/MAP4-SVM-coconut.all.pkl \
    --output model/map4_svm_final.joblib --test-size 0.2 --random-seed 42

This script expects the `.pkl` produced by the Coconut-TMAP-SVM repo and will
train a fast `LinearSVC` wrapped by `CalibratedClassifierCV` to provide
probabilities. It saves the trained pipeline with `joblib`.
"""
import argparse
import pickle
from pathlib import Path

import numpy as np
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split
from sklearn.metrics import balanced_accuracy_score, matthews_corrcoef, f1_score, classification_report
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib


def load_map4_pkl(pkl_path: Path):
    with open(pkl_path, 'rb') as f:
        try:
            import dill
            data = dill.load(f)
        except Exception:
            f.seek(0)
            data = pickle.load(f)

    # Try common key names
    if isinstance(data, dict):
        # common keys used in repo: 'fp' / 'X' / 'map4' and 'y' / 'labels'
        if 'X' in data:
            X = data['X']
        elif 'fp' in data:
            X = data['fp']
        elif 'map4' in data:
            X = data['map4']
        else:
            # try first array-like entry
            for v in data.values():
                if hasattr(v, 'shape') and v.ndim == 2:
                    X = v
                    break

        if 'y' in data:
            y = data['y']
        elif 'labels' in data:
            y = data['labels']
        else:
            # try to find 1D array-like
            y = None
            for v in data.values():
                if hasattr(v, 'shape') and v.ndim == 1:
                    y = v
                    break

        if y is None:
            raise ValueError('Could not locate labels array in the .pkl file')

        return np.array(X), np.array(y)

    # fallback: assume it's an array-like of fingerprints and labels separate
    raise ValueError('Unsupported .pkl structure: expected dict with fingerprints and labels')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data', required=True, help='Path to MAP4-SVM-coconut.all.pkl')
    p.add_argument('--output', default='model/map4_svm_final.joblib', help='Output path for trained model')
    p.add_argument('--test-size', type=float, default=0.2)
    p.add_argument('--random-seed', type=int, default=42)
    args = p.parse_args()

    data_path = Path(args.data)
    print('Loading', data_path)
    X, y = load_map4_pkl(data_path)
    print('X shape', getattr(X, 'shape', None), 'y shape', getattr(y, 'shape', None))

    X = np.asarray(X)
    y = np.asarray(y)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=args.test_size, stratify=y, random_state=args.random_seed)

    # pipeline: scaler + LinearSVC + calibration
    svc = LinearSVC(class_weight='balanced', max_iter=5000)
    clf = CalibratedClassifierCV(svc, cv=3)
    pipe = Pipeline([('scaler', StandardScaler()), ('clf', clf)])

    print('Training model...')
    pipe.fit(X_train, y_train)

    print('Evaluating on test set...')
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)

    bal = balanced_accuracy_score(y_test, y_pred)
    mcc = matthews_corrcoef(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='macro')

    print('Balanced accuracy:', bal)
    print('MCC:', mcc)
    print('Macro F1:', f1)
    print('\nClassification report:\n')
    print(classification_report(y_test, y_pred))

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({'pipeline': pipe, 'classes': np.unique(y)}, out)
    print('Saved trained model to', out)


if __name__ == '__main__':
    main()
