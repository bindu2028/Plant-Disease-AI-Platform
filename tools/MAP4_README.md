# Reproducing MAP4 + SVM (authors' environment)

This folder contains a small Docker/conda skeleton to reproduce the MAP4 fingerprint computation and SVM training used by the Coconut-TMAP-SVM authors.

Prerequisites:
- Docker installed (able to run Linux containers)
- ~10–50 GB free disk space (depends on conda packages and RDKit)

Build and run (example):

```bash
# From repository root
docker build -t coconut-map4 -f tools/MAP4.Dockerfile .
docker run --rm -it -v "$(pwd)/external/Coconut-TMAP-SVM:/workspace/Coconut-TMAP-SVM" coconut-map4
```

Inside the container:
- `conda activate coconut-map4`
- Follow the authors' notebooks in `/workspace/Coconut-TMAP-SVM` to compute MAP4 fingerprints and train the SVM.

Notes:
- The authors' precomputed `.pkl` file may be incompatible with your host Python/dill versions; rebuild MAP4 inside the reproduced conda env to avoid unpickling issues.
- RDKit must be installed via conda-forge (already included in `environment.yml` if present) — if not, add `-c conda-forge rdkit` to the environment.

If you'd like, I can extend this Dockerfile to automate running the specific notebook steps and producing a trained `MAP4-SVM-coconut.all.pkl` artifact (will take several hours depending on CPU).
Reproducing MAP4 + SVM (author pipeline) — instructions

This project includes the Coconut-TMAP-SVM artifacts but reproducing the authors'
MAP4 fingerprint computation and SVM training requires a conda environment with
RDKit and the specific library versions used by the authors. Below are steps to
reproduce MAP4+SVM locally or in a container.

1) Install Miniconda (if not installed)

- Windows: https://docs.conda.io/en/latest/miniconda.html

2) Create conda env using the repository environment file

```bash
cd external/Coconut-TMAP-SVM
conda env create -f environment.yml -n coconut-map4
conda activate coconut-map4
```

3) Rebuild MAP4 `.pkl` and train SVM

The repository includes notebooks and scripts; recommended flow:

```bash
# From external/Coconut-TMAP-SVM
# Recompute MAP4 for each split (this takes time depending on CPU/RDKit)
python scripts/reassemble_map4.py --recompute --out data/MAP4-SVM-coconut.all.pkl

# Or follow the provided notebooks in order: 01-data_extr_property_calc.ipynb -> 03_MAP4SVM.ipynb
# To run notebooks headlessly (nbconvert) or open in Jupyter.

# After having the assembled pkl, run the training script in the main repo
cd ../../
python model/train_map4_svm.py --data external/Coconut-TMAP-SVM/data/MAP4-SVM-coconut.all.pkl --output model/map4_svm_final.joblib
```

4) Notes and troubleshooting

- The original `.pkl` files may contain pickled code objects serialized with `dill` that are incompatible across Python versions or dill versions. If you see errors like `code expected at least 16 arguments, got 15`, recreate the .pkl using the conda environment above and the authors' scripts.
- If you need a reproducible cloud run, consider building a Docker image with Miniconda and RDKit. Example Dockerfile skeleton:

```dockerfile
FROM continuumio/miniconda3
COPY external/Coconut-TMAP-SVM/environment.yml /tmp/env.yml
RUN conda env create -f /tmp/env.yml -n coconut-map4 && conda clean -afy
SHELL ["/bin/bash", "-lc"]
RUN conda activate coconut-map4
# copy repo and run notebooks or scripts
```

5) If you want, I can:
- Prepare a working Dockerfile that reproduces the authors' environment and runs the MAP4 notebook headlessly, or
- Attempt to run the authors' environment here if you install Miniconda on this machine.

Choose which approach you prefer and I'll prepare the necessary artifacts.
