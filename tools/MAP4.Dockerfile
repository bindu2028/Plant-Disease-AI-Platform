# MAP4 reproduction Dockerfile skeleton
# Builds a conda environment like the authors' environment in external/Coconut-TMAP-SVM/environment.yml

FROM continuumio/miniconda3:latest

WORKDIR /workspace

COPY external/Coconut-TMAP-SVM/environment.yml /workspace/environment.yml

RUN conda env create -f /workspace/environment.yml -n coconut-map4 \
    && conda clean -afy

SHELL ["/bin/bash", "-lc"]

# Activate the environment and provide a convenient entrypoint to run the MAP4 notebooks
ENTRYPOINT ["/bin/bash", "-lc", "source activate coconut-map4 && exec bash"]
