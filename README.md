# CODE-AE-ADV Figure 4: pretrained evaluation on a MacBook

> Repository: [ZizheZhou/Assignment-3-for-TRGN599](https://github.com/ZizheZhou/Assignment-3-for-TRGN599)

## Submission files

| File or folder | Purpose |
| --- | --- |
| [report.md](report.md) | Editable report source; polish this file first |
| [PDF report](output/pdf/CODE_AE_Figure4_Report.pdf) | Rendered snapshot of the Markdown report |
| [results/comparison.csv](results/comparison.csv) | All 14 reference-versus-reproduced comparisons, SDs, and gaps |
| [results/fold_results.csv](results/fold_results.csv) | All 70 checkpoint evaluations |
| [results/run_metadata.json](results/run_metadata.json) | Runtime, cohorts, unchanged-checkpoint verification, and provenance |
| [evaluation.log](evaluation.log) | Recorded evaluation console output |
| [reference_results/](reference_results/) | Authors' numerical references, input hashes, and AI prompt log |
| [AI interaction log](docs/AI_INTERACTION_LOG.md) | Full user prompt log with outcomes and disclosure |
| [reproduce_figure4.py](reproduce_figure4.py) | Main inference-only evaluation script |
| [prepare_data.py](prepare_data.py) | Downloads and verifies eight required original data files |
| [diagnose_numerics.py](diagnose_numerics.py) | Separate numerical tie-sensitivity check |
| [tools/render_report.py](tools/render_report.py) | Rebuilds the report PDF from Markdown |

The main report occupies three pages, excluding references and the prompt-log appendix. The PDF is a snapshot; after editing the Markdown, regenerate it using the instructions below. Local environments, downloaded datasets, pretrained models, caches, and temporary page images are intentionally excluded from this repository. See **Set up and rerun** to obtain the authors' original inputs and models.

This project evaluates the authors' CodeOcean pretrained models on the seven clinical tasks in Figure 4 of He et al. (2022), *A context-aware deconfounding autoencoder for robust prediction of personalized clinical drug response from cell-line compound screening*, Nature Machine Intelligence, DOI: [10.1038/s42256-022-00541-0](https://doi.org/10.1038/s42256-022-00541-0).

No encoder training, classifier fitting, fine-tuning, or checkpoint selection is performed. All five released checkpoints per task and metric are evaluated: 7 tasks × 2 metrics × 5 checkpoints = 70 evaluations. Results compare against the authors' published CodeOcean outputs, not values digitized from the paper's bars.

## Results obtained on this MacBook

| Task | Patients | AUROC reference | AUROC reproduced | Gap | AUPRC reference | AUPRC reproduced | Gap |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemcitabine, diagnosis | 92 | 0.683980 | 0.684029 | +0.000049 | 0.586534 | 0.586521 | -0.000013 |
| 5-Fluorouracil, diagnosis | 60 | 0.698629 | 0.698629 | 0 | 0.775687 | 0.775687 | 0 |
| Temozolomide, relapse | 46 | 0.753497 | 0.753497 | 0 | 0.745401 | 0.745401 | 0 |
| Gemcitabine, relapse | 46 | 0.610208 | 0.610208 | 0 | 0.718265 | 0.718265 | 0 |
| Cisplatin, relapse | 40 | 0.663000 | 0.663000 | 0 | 0.789629 | 0.789629 | 0 |
| Sorafenib, relapse | 26 | 0.743195 | 0.743195 | 0 | 0.758844 | 0.758844 | 0 |
| 5-Fluorouracil, relapse | 21 | 0.798182 | 0.798182 | 0 | 0.806914 | 0.806914 | 0 |

Twelve of fourteen metric means, including every fold for those twelve metrics, match the reference exactly. The largest absolute mean gap is 0.00004914004914. Gap means reproduced minus reference. The full-precision comparison and population standard deviations (ddof=0) are in `results/comparison.csv`; all 70 fold values are in `results/fold_results.csv`.

### Numerical discrepancy

The small discrepancies are confined to the gemcitabine diagnosis cohort (37 responders, 55 non-responders). A targeted numerical check found that changing only inference batch size changes score ties and the resulting metrics for some of its checkpoints. For AUROC checkpoint 4, batch size 1 produces one mixed-label tied score pair and exactly matches the reference; batch sizes 64 and 92 break the tie and change AUROC by 0.0002457002457. This equals half of one positive/negative pair's contribution, 0.5/(37×55); averaging over five checkpoints gives the observed mean gap. The AUPRC checkpoints also show batch-sensitive scores and ties. This supports floating-point/tie sensitivity as an explanation; the original platform's raw predictions are unavailable, so it does not establish the cause of every AUPRC discrepancy.

The primary results retain the authors' batch size 64 and are not replaced with settings chosen to match a target. Diagnostic results are in `results/numerical_diagnostics.json`.

## Sources

- [CodeOcean capsule](https://codeocean.com/capsule/1993810/tree/v1), displayed as Published v1.1. Its `code/model_save/code_adv_norm/{auroc,auprc}/{task}/target_classifier_{0..4}.pt` files provide the pretrained models. Its published run dated August 3, 2022 provides `CODEAE_Fig4_auroc` and `CODEAE_Fig4_auprc`, preserved in `reference_results/`.
- [Original dataset, Zenodo record 4776448](https://zenodo.org/records/4776448), version 2.0. Only eight required files are downloaded. ZIP CRC checks validate each extracted member, and `vendor/data_manifest.json` records SHA-256 checksums.
- [Authors' GitHub repository](https://github.com/XieResearchGroup/CODE-AE). The CodeOcean export is used for evaluation because it includes the checkpoints and its reproduction script differs from the GitHub version.

The authors' code and models retain their supplied CC BY-NC 4.0 license (`vendor/code/LICENSE`). Downloaded data and third-party files are excluded from Git tracking.

## Set up and rerun

Use Python 3.12 on macOS. The actual run used native arm64 CPU, Python 3.12.16, PyTorch 2.6.0, NumPy 1.26.4, pandas 2.2.3, and scikit-learn 1.4.2; complete package pins are in `requirements.txt`.

1. Open the CodeOcean capsule, choose **Capsule → Export**, and export without data. Extract `capsule-1993810.zip` into `vendor/`, so that `vendor/code/model_save/` exists.
2. Create the environment and fetch the required original data:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python prepare_data.py
```

3. Run all seven tasks:

```bash
.venv/bin/python -u reproduce_figure4.py > evaluation.log 2>&1
```

For a smaller documented reproduction, evaluate only temozolomide:

```bash
.venv/bin/python reproduce_figure4.py --tasks tem --output results_temozolomide
```

Optional numerical diagnostic (does not replace the main results):

```bash
.venv/bin/python diagnose_numerics.py
```

## Evaluation protocol and deviations

The main runner imports the unmodified CodeOcean model classes, clinical dataset loaders, and `fine_tuning.reproduce_result` evaluation routine. The original model architecture, weights, 1,426 expression features, clinical label construction, L2 normalization, sigmoid scoring, batch size 64, and metric-specific checkpoints are retained. AUPRC is trapezoidal area under `precision_recall_curve`, not average precision. Each metric uses its corresponding checkpoint directory; AUROC and AUPRC do not necessarily come from the same fitted model.

Diagnosis cohorts use the supplied responder/non-responder matrices. For the other five tasks, the authors' code removes patients with duplicate treatment records, averages expression by patient barcode, and labels patients according to whether new-tumour-event timing exceeds the cohort median. The complete original clinical cohorts are evaluated; this is not a patient subset experiment.

Documented execution differences:

- Native macOS CPU and modern Python/library versions replace the archived Linux/CUDA environment.
- A wrapper supplies `map_location='cpu'` and `weights_only=True` to checkpoint loading. The authors' source files are not edited.
- Unused cell-line training/validation data loaders are skipped. They are irrelevant to inference from already selected checkpoint models; the original clinical test loaders are retained.
- Inference random seeds are fixed per checkpoint; shuffled batch membership can differ from the historical run.

The script uses `torch.inference_mode()` and performs no fitting or optimizer updates. SHA-256 hashes of all 70 checkpoints are verified unchanged after evaluation. Platform, versions, cohort counts, source-code hashes, checkpoint hashes, deviations, and runtime are recorded in `results/run_metadata.json`.

## Interpretation

This reproduces inference and metric calculation with the authors' existing models and existing clinical cohorts. It does not independently reproduce model training or demonstrate performance on new patients. The clinical cohorts are small (21–92 patients per task). The numerical reference is explicitly the published capsule output; no claim is made that these files are the exact source used to draw every journal figure bar.

## Edit and rebuild the report

Edit `report.md` in any Markdown editor. Explicit `<!-- PAGEBREAK -->` markers separate the report body, references, and appendix. The renderer handles the paragraphs, headings, quotations, and result table used by this report.

```bash
.venv/bin/python -m pip install -r requirements-report.txt
.venv/bin/python tools/render_report.py
```

The output is `output/pdf/CODE_AE_Figure4_Report.pdf`. macOS uses Times New Roman when available; other systems use the standard PDF Times fonts. Recheck the three-page main-body limit after manual edits.

## AI assistance and attribution

Codex assisted with source inspection, file retrieval, inference setup and execution, diagnostic checks, report drafting, and repository organization. The report includes the initial nine prompts; [docs/AI_INTERACTION_LOG.md](docs/AI_INTERACTION_LOG.md) also records subsequent editing and repository requests. Numerical results come from the recorded local run, with no retraining. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for source attribution and licensing notes.
