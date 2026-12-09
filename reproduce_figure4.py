"""Evaluate the CodeOcean Figure 4 checkpoints on CPU; never fit any model."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import sys
import time
import warnings

BASE = Path(__file__).resolve().parent
CODE = BASE / "vendor" / "code"
sys.path.insert(0, str(CODE))

import numpy as np
import pandas as pd
import sklearn
import torch
import data
import data_config
import fine_tuning

TASK_NAMES = {
    "tgem": "Gemcitabine (diagnosis)", "tfu": "5-Fluorouracil (diagnosis)",
    "tem": "Temozolomide (relapse)", "gem": "Gemcitabine (relapse)",
    "cis": "Cisplatin (relapse)", "sor": "Sorafenib (relapse)",
    "fu": "5-Fluorouracil (relapse)",
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", nargs="+", choices=list(TASK_NAMES), default=list(TASK_NAMES))
    parser.add_argument("--output", type=Path, default=BASE / "results")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    os.chdir(CODE)  # Preserve the authors' relative data paths.
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    data.set_seed(2020)
    warnings.filterwarnings("ignore", category=FutureWarning)

    # The original routine loads CUDA-tagged checkpoints without map_location.
    original_load = torch.load
    def load_on_cpu(*positional, **kwargs):
        kwargs.update(map_location="cpu", weights_only=True)
        return original_load(*positional, **kwargs)
    torch.load = load_on_cpu

    params = json.loads((CODE / "model_save/train_params.json").read_text())
    params.update(params["labeled"])
    params["device"] = "cpu"
    features = pd.read_csv(data_config.gex_feature_file, index_col=0)
    params["input_dim"] = features.shape[1]
    mapping = pd.read_csv(data_config.gdsc_tcga_mapping_file, index_col=0)
    references = {m: json.loads((BASE / "reference_results" / f"CODEAE_Fig4_{m}.json").read_text())
                  for m in ["auroc", "auprc"]}
    checkpoint_dir = CODE / "model_save/code_adv_norm"
    checkpoints = [checkpoint_dir / m / t / f"target_classifier_{f}.pt"
                   for m in references for t in args.tasks for f in range(5)]
    checksums = {str(p.relative_to(BASE)): sha256(p) for p in checkpoints}
    folds, comparisons, cohorts = [], [], {}
    start = time.perf_counter()

    for task in args.tasks:
        if task in ["tgem", "tfu"]:
            loader = data.get_tcga_preprocessed_labeled_dataloaders(
                features, drug=task[1:], batch_size=64)
        else:
            loader = data.get_tcga_labeled_dataloaders(
                features, drug=mapping.loc[task, "drug_name"], batch_size=64)
        labels = loader.dataset.tensors[1].numpy()
        cohorts[task] = {"samples": len(labels), "positive": int(labels.sum()),
                         "negative": int(len(labels)-labels.sum())}
        assert len(np.unique(labels)) == 2
        assert loader.dataset.tensors[0].shape[1] == params["input_dim"]
        for metric in references:
            observed = []
            for fold in range(5):
                data.set_seed(2020 + fold)
                with torch.inference_mode():
                    history = fine_tuning.reproduce_result(
                        train_dataloader=None, val_dataloader=None, seed=fold,
                        task_save_folder=str(checkpoint_dir / metric / task),
                        test_dataloader=loader, metric_name=metric,
                        normalize_flag=True, **params)
                value = float(history[metric][0])
                reference = references[metric][task][0][fold]
                observed.append(value)
                folds.append({"task": task, "metric": metric, "fold": fold,
                              "value": value, "reference": reference, "gap": value-reference})
            ref = references[metric][task][0]
            mean, ref_mean = statistics.mean(observed), statistics.mean(ref)
            comparisons.append({
                "task": task, "task_name": TASK_NAMES[task], "metric": metric,
                "n_patients": len(labels), "reproduced_mean": mean,
                "reproduced_sd": statistics.pstdev(observed),
                "reference_mean": ref_mean, "reference_sd": statistics.pstdev(ref),
                "signed_gap": mean-ref_mean, "absolute_gap": abs(mean-ref_mean),
                "max_fold_absolute_gap": max(abs(a-b) for a,b in zip(observed, ref)),
            })
            print(f"RESULT {task} {metric}: {mean:.9f}; reference={ref_mean:.9f}; gap={mean-ref_mean:+.9f}", flush=True)

    assert all(sha256(BASE / name) == checksum for name, checksum in checksums.items()), "Checkpoint changed"
    for name, rows in [("fold_results.csv", folds), ("comparison.csv", comparisons)]:
        with (output / name).open("w") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    metadata = {
        "platform": platform.platform(), "machine": platform.machine(),
        "python": platform.python_version(), "torch": torch.__version__,
        "numpy": np.__version__, "pandas": pd.__version__, "sklearn": sklearn.__version__,
        "device": "cpu", "threads": torch.get_num_threads(), "training_performed": False,
        "checkpoint_hashes_unchanged": True, "elapsed_evaluation_seconds": time.perf_counter()-start,
        "input_shape": list(features.shape), "cohorts": cohorts,
        "checkpoint_sha256": checksums,
        "code_sha256": {n: sha256(CODE / n) for n in ["data.py", "fine_tuning.py", "mlp.py", "encoder_decoder.py", "evaluation_utils.py"]},
        "model_source": "https://codeocean.com/capsule/1993810/tree/v1",
        "data_source": "https://zenodo.org/records/4776448",
        "deviations": [
            "Native macOS arm64 CPU with Python 3.12 / modern libraries instead of archived Linux CUDA environment.",
            "torch.load forced to CPU with weights_only=True; author source files are unchanged.",
            "Unused cell-line training/validation loaders skipped; all five supplied checkpoint models are evaluated on the original clinical cohorts.",
            "Fixed inference seed per checkpoint; evaluation sample order may differ from capsule.",
        ],
    }
    (output / "run_metadata.json").write_text(json.dumps(metadata, indent=2)+"\n")
    print(f"Saved {len(folds)} checkpoint evaluations to {output}", flush=True)


if __name__ == "__main__":
    main()
