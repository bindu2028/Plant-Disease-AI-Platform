import requests
import json

# Adjust URL to your running API. For quick dev use the local_smiles_api at port 5001.
URL = 'http://127.0.0.1:5001/predict/smiles'

def main():
    smiles = 'CCO'
    resp = requests.post(URL, json={'smiles': smiles}, timeout=10)
    print('Status:', resp.status_code)
    try:
        print(json.dumps(resp.json(), indent=2))
    except Exception:
        print(resp.text)

if __name__ == '__main__':
    main()
