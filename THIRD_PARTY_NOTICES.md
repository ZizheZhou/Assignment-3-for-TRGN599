# Sources and attribution

This repository documents an academic reproduction of He, D., Liu, Q., Wu, Y., and Xie, L. (2022), *A context-aware deconfounding autoencoder for robust prediction of personalized clinical drug response from cell-line compound screening*, Nature Machine Intelligence 4, 879-892. https://doi.org/10.1038/s42256-022-00541-0

## Authors' implementation and pretrained models

Source: https://codeocean.com/capsule/1993810/tree/v1 and https://github.com/XieResearchGroup/CODE-AE

The authors' code and model export includes a Creative Commons Attribution-NonCommercial 4.0 license. This repository does not redistribute the exported implementation or checkpoint weights. Follow the README to download the capsule and consult its included license for permitted use. The `reference_results/` files identify the authors' published numerical output and source capsule.

## Original data

Source: CODE-AE Datasets, version 2.0, https://zenodo.org/records/4776448

The Zenodo record identifies the dataset under Creative Commons Attribution 4.0. The original datasets are not committed here. `prepare_data.py` obtains the required files directly from the original archive; `reference_results/data_manifest.json` records file hashes and provenance. Consult the source record and any dataset-specific terms for reuse.

## Reproduction outputs

The report, wrapper scripts, local evaluation outputs, environment records, and numerical diagnostic document the run performed for this assignment. They do not imply authorship of CODE-AE or independent training of the supplied models. AI assistance is disclosed in the report and prompt log.
