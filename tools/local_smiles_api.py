"""Lightweight local API for SMILES inference (no DB, no auth).

Run this when you want a quick local endpoint to test SMILES predictions without
starting the full backend stack.

Usage:
  python tools/local_smiles_api.py

Then POST JSON {"smiles": "CCO"} to http://127.0.0.1:5001/predict/smiles
"""
from flask import Flask, request, jsonify
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from model.infer_smiles import predict_smiles, predict_proba_smiles

app = Flask('local_smiles_api')


@app.route('/predict/smiles', methods=['POST'])
def predict_smiles_route():
    if not request.is_json:
        return jsonify({'error': 'Expected application/json'}), 400
    data = request.get_json()
    smiles = data.get('smiles')
    if not smiles:
        return jsonify({'error': 'Missing `smiles` in JSON body'}), 400
    try:
        pred_idx, classes, probs = predict_smiles(smiles)
        label = classes[pred_idx] if classes is not None else str(pred_idx)
        return jsonify({'status': 'ok', 'prediction': {'index': pred_idx, 'label': label, 'probs': probs}}), 200
    except Exception as exc:
        return jsonify({'error': str(exc)}), 500


if __name__ == '__main__':
    print('Starting local SMILES inference API on http://127.0.0.1:5001')
    app.run(host='127.0.0.1', port=5001, debug=False)
