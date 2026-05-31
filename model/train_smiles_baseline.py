#!/usr/bin/env python3
"""Train a fast SMILES n-gram baseline classifier.

This avoids RDKit and MAP4 by using character n-grams over SMILES strings.
It's fast and works without conda/rdkit; useful as a quick baseline.
"""
from pathlib import Path
import gzip, csv
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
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
                # Expect coconut_id, SMILES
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

    # char n-grams on SMILES: 2-6 captures substructure tokens roughly
    vec = CountVectorizer(analyzer='char_wb', ngram_range=(2,6), max_features=50000)
    lr = LogisticRegression(max_iter=2000, class_weight='balanced', solver='saga')
    clf = CalibratedClassifierCV(lr, cv=3)
    pipe = Pipeline([('vec', vec), ('clf', clf)])

    print('Fitting pipeline...')
    pipe.fit(X_train, y_train)

    print('Evaluating...')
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

    out = root / 'model' / 'smiles_baseline.joblib'
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({'pipeline': pipe, 'classes': np.unique(y)}, out)
    print('Saved baseline to', out)


if __name__ == '__main__':
    main()
