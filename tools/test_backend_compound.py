import requests, json

URL = 'http://127.0.0.1:5000/api/predict/compound'

def main():
    smiles = 'CCO'
    try:
        resp = requests.post(URL, json={'smiles': smiles}, timeout=10)
        print('Status:', resp.status_code)
        print(json.dumps(resp.json(), indent=2))
    except Exception as e:
        print('Request failed:', e)

if __name__ == '__main__':
    main()
