#!/usr/bin/env python3
"""Quick randomized hyperparameter search for the SMILES incremental baseline.

Uses a small stratified subset to keep runtime short (few minutes).
Saves the best pipeline to `smiles_baseline_best.joblib`.
"""
from pathlib import Path
import gzip, csv
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, RandomizedSearchCV, StratifiedShuffleSplit
from sklearn.metrics import balanced_accuracy_score, matthews_corrcoef, f1_score, classification_report
import joblib
from scipy.stats import expon
import random


def load_smiles_from_data(root: Path):
    data_dir = root / 'external' / 'Coconut-TMAP-SVM' / 'data'
    files = [
        (data_dir / 'plants.csv.gz', 0),
        (data_dir / 'fungi.csv.gz', 1),
        (data_dir / 'bacteria.csv.gz', 2),
    ]
    smiles = []
    labels = []
    for p,label in files:
        if not p.exists():
            continue
        with gzip.open(p,'rt',encoding='utf-8') as f:
            rdr=csv.reader(f)
            header=next(rdr, None)
            for row in rdr:
                if len(row) < 2:
                    continue
                s = row[1].strip()
                if not s:
                    continue
                smiles.append(s)
                labels.append(label)
    return np.array(smiles), np.array(labels)


def main(random_seed=42):
    root = Path(__file__).resolve().parents[1]
    X, y = load_smiles_from_data(root)
    print('Loaded', len(X), 'molecules')

    # Use small stratified subset for quick tuning
    sss = StratifiedShuffleSplit(n_splits=1, test_size=0.8, train_size=0.2, random_state=random_seed)
    idx_train, _ = next(sss.split(X, y))
    X_sub, y_sub = X[idx_train], y[idx_train]
    print('Tuning on subset:', len(X_sub), 'samples')

    pipe = Pipeline([
        ('vec', HashingVectorizer(analyzer='char_wb', ngram_range=(2,6), n_features=2**16)),
        ('clf', SGDClassifier(max_iter=1000, tol=1e-3, random_state=random_seed))
    ])

    param_dist = {
        'vec__n_features': [2**14, 2**15, 2**16, 2**17],
        'clf__alpha': [1e-5, 1e-4, 1e-3, 1e-2],
        'clf__loss': ['log_loss', 'modified_huber'],
        'clf__penalty': ['l2', 'elasticnet']
    }

    rs = RandomizedSearchCV(pipe, param_distributions=param_dist, n_iter=6, cv=3, verbose=2, n_jobs=2, random_state=random_seed)

    rs.fit(X_sub, y_sub)

    print('Best params:', rs.best_params_)

    # Evaluate on held-out test split from original data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=random_seed)
    best = rs.best_estimator_
    best.fit(X_train, y_train)
    y_pred = best.predict(X_test)

    bal = balanced_accuracy_score(y_test, y_pred)
    mcc = matthews_corrcoef(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='macro')
    print('Balanced accuracy:', bal)
    print('MCC:', mcc)
    print('Macro F1:', f1)
    print('\nClassification report:\n')
    print(classification_report(y_test, y_pred))

    out = root / 'model' / 'smiles_baseline_best.joblib'
    joblib.dump({'pipeline': best, 'classes': np.unique(y)}, out)
    print('Saved best model to', out)


if __name__ == '__main__':
    main()
