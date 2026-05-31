Local dev guide — SMILES inference and quick API

This repository contains a tuned SMILES baseline model and helpers to run fast
local tests without starting the full backend stack.

1) Quick local SMILES API (recommended for testing)

Run:

```bash
python tools/local_smiles_api.py
```

Then POST JSON to test:

```bash
curl -s -X POST http://127.0.0.1:5001/predict/smiles \
  -H "Content-Type: application/json" \
  -d '{"smiles":"CCO"}' | jq
```

Or use the provided test script (requires `requests`):

```bash
python tools/test_predict_compound.py
```

2) Dev endpoint in the full backend

If you run the full backend (`python backend/app.py`) you can also POST to the
unprotected dev endpoint (NOT FOR PRODUCTION):

```
POST http://127.0.0.1:5000/api/predict/compound/dev
Content-Type: application/json
{
  "smiles": "CCO"
}
```

This route uses the same `infer_smiles` helper as the local API but runs inside
your backend process (useful when testing backend wiring).

3) Integration with mobile/web UI

- The frontend should POST JSON `{ "smiles": "..." }` to `/api/predict/compound`.
- The backend accepts SMILES JSON (protected route) and returns a result; during
development you can use the dev route above or run `local_smiles_api.py` and
point the frontend at `http://127.0.0.1:5001/predict/smiles`.

4) Next steps

- If you want, I can add a small UI button in the web/mobile app to submit a
  SMILES string and render the result.
- For production, the dev endpoint must be removed and the app should rely on
  the protected route with proper auth and DB-backed prediction history.
