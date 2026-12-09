# CODE-AE-ADV Figure 4 reference results

Source: authors' CodeOcean capsule, https://codeocean.com/capsule/1993810/tree/v1 (Published v1.1; Published Result run dated August 3, 2022).

The two JSON files transcribe the numerical contents of /results/CODEAE_Fig4_auroc and /results/CODEAE_Fig4_auprc as displayed by CodeOcean. Each task has five values. These are authors' released reproduction outputs; they have not been independently established as the exact source data used to draw the journal figure.

The CSV contains means and population standard deviations (ddof=0), calculated from the five values, retaining full floating-point precision. The completed model evaluation compares these reference means and individual folds with the local results in ../results/.

The tgem and tfu tasks use tumour-response diagnosis labels. The remaining tasks use the new-tumour-event timing endpoint. Different AUROC/AUPRC checkpoint directories may contain separately selected models, so use the matching checkpoint set for each metric.

Signed gap = reproduced mean minus reference mean. Absolute gap = abs(signed gap).

`data_manifest.json` records ZIP-verified original input filenames, sizes, and SHA-256 checksums. `ai_prompt_log.json` preserves the initial nine user prompts; the extended human-readable log is in `../docs/AI_INTERACTION_LOG.md`.
