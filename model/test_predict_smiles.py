import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from model.infer_smiles import predict_smiles


def main():
    smiles = 'CCO'
    print('Testing predict_smiles on:', smiles)
    print(predict_smiles(smiles))


if __name__ == '__main__':
    main()
