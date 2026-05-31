Quick guide: Train MAP4 + SVM baseline

Prerequisites
- Clone the Coconut-TMAP-SVM repository into `external/Coconut-TMAP-SVM` (already done by the helper script).
- Reassemble the `MAP4-SVM-coconut.all.pkl` as shown in the external repo `scripts/reassemble_map4.py`.
- Create a conda environment using the provided `environment.yml` from the Coconut repo or install these pip packages:

```
pip install scikit-learn joblib numpy
```

Train

```
python model/train_map4_svm.py --data external/Coconut-TMAP-SVM/data/MAP4-SVM-coconut.all.pkl \
  --output model/map4_svm_final.joblib --test-size 0.2
```

Output
- `model/map4_svm_final.joblib`: trained model pipeline (StandardScaler + Calibrated LinearSVC)

Notes
- This is a fast baseline intended to reproduce the paper's approach quickly. For production or best accuracy use the original `03_MAP4SVM.ipynb` from the Coconut repo (SVM with MAP4 kernel and full hyperparameter tuning).
