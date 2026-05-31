#!/usr/bin/env python3
"""Faster SMILES n-gram baseline: reduced features, no calibration, parallel training."""
from pathlib import Path
import gzip, csv
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import balanced_accuracy_score, matthews_corrcoef, f1_score, classification_report
import joblib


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


def main():
    root = Path(__file__).resolve().parents[1]
    X_smiles, y = load_smiles_from_data(root)
    print('Loaded', len(X_smiles), 'molecules')

    X_train, X_test, y_train, y_test = train_test_split(X_smiles, y, test_size=0.2, stratify=y, random_state=42)

    # Faster config: fewer features and no calibration
    vec = CountVectorizer(analyzer='char_wb', ngram_range=(2,6), max_features=20000)
    lr = LogisticRegression(max_iter=2000, class_weight='balanced', solver='saga', n_jobs=-1)
    pipe = Pipeline([('vec', vec), ('clf', lr)])

    print('Fitting fast pipeline...')
    pipe.fit(X_train, y_train)

    print('Evaluating...')
    y_pred = pipe.predict(X_test)

    bal = balanced_accuracy_score(y_test, y_pred)
    mcc = matthews_corrcoef(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='macro')
    print('Balanced accuracy:', bal)
    print('MCC:', mcc)
    print('Macro F1:', f1)
    print('\nClassification report:\n')
    print(classification_report(y_test, y_pred))

    out = root / 'model' / 'smiles_baseline_fast.joblib'
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({'pipeline': pipe, 'classes': np.unique(y)}, out)
    print('Saved fast baseline to', out)


if __name__ == '__main__':
    main()
