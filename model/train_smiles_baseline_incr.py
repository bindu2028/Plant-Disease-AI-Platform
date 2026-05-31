#!/usr/bin/env python3
"""Incremental SMILES baseline using HashingVectorizer + SGDClassifier for fast training.

This trains quickly on large text feature spaces and supports partial_fit.
"""
from pathlib import Path
import gzip, csv
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import balanced_accuracy_score, matthews_corrcoef, f1_score, classification_report
import joblib
from sklearn.utils import shuffle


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


def batch_iter(X, y, batch_size=4096):
    n = len(X)
    for i in range(0, n, batch_size):
        yield X[i:i+batch_size], y[i:i+batch_size]


def main():
    root = Path(__file__).resolve().parents[1]
    X, y = load_smiles_from_data(root)
    print('Loaded', len(X), 'molecules')

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    vec = HashingVectorizer(analyzer='char_wb', ngram_range=(2,6), n_features=2**18)  # 262k features
    clf = SGDClassifier(loss='log_loss', max_iter=1, tol=None)

    classes = np.unique(y_train)

    epochs = 4
    batch_size = 4096

    print('Starting incremental training: epochs=%d batch_size=%d' % (epochs, batch_size))
    for ep in range(epochs):
        Xs, ys = shuffle(X_train, y_train, random_state=42+ep)
        for xb, yb in batch_iter(Xs, ys, batch_size=batch_size):
            Xb = vec.transform(xb)
            clf.partial_fit(Xb, yb, classes=classes)
        print(' epoch', ep+1, 'complete')

    print('Evaluating...')
    X_test_vec = vec.transform(X_test)
    y_pred = clf.predict(X_test_vec)

    bal = balanced_accuracy_score(y_test, y_pred)
    mcc = matthews_corrcoef(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='macro')
    print('Balanced accuracy:', bal)
    print('MCC:', mcc)
    print('Macro F1:', f1)
    print('\nClassification report:\n')
    print(classification_report(y_test, y_pred))

    out = root / 'model' / 'smiles_baseline_incr.joblib'
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({'vectorizer': vec, 'classifier': clf, 'classes': classes}, out)
    print('Saved incremental baseline to', out)


if __name__ == '__main__':
    main()
