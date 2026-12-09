"""Check numerical sensitivity of tgem checkpoints; does not modify primary results."""
import json
import os
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import auc, precision_recall_curve, roc_auc_score

BASE = Path(__file__).resolve().parent
CODE = BASE / "vendor/code"
sys.path.insert(0, str(CODE))
import data
from mlp import MLP
from encoder_decoder import EncoderDecoder


def main():
    os.chdir(CODE)
    torch.set_num_threads(4)
    features = pd.read_csv("../data/preprocessed_dat/uq1000_feature.csv", index_col=0)
    loader = data.get_tcga_preprocessed_labeled_dataloaders(features, "gem", 64)
    x, y = loader.dataset.tensors
    records = []
    for metric in ["auroc", "auprc"]:
        refs = json.loads((BASE / f"reference_results/CODEAE_Fig4_{metric}.json").read_text())["tgem"][0]
        for fold in range(5):
            model = EncoderDecoder(MLP(1426, 128, [512, 256], dop=.1), MLP(128, 1, [64, 32]), True)
            model.load_state_dict(torch.load(
                f"model_save/code_adv_norm/{metric}/tgem/target_classifier_{fold}.pt",
                map_location="cpu", weights_only=True))
            model.eval()
            for size in [1, 64, len(y)]:
                with torch.inference_mode():
                    scores = torch.cat([torch.sigmoid(model(a)) for a in x.split(size)]).numpy().ravel()
                precision, recall, _ = precision_recall_curve(y, scores)
                value = roc_auc_score(y, scores) if metric == "auroc" else auc(recall, precision)
                tied_pairs = sum(int((scores[y == 1] == v).sum()) * int((scores[y == 0] == v).sum()) for v in np.unique(scores))
                records.append(dict(metric=metric, fold=fold, batch_size=size, value=float(value),
                                    reference=refs[fold], mixed_label_tied_pairs=tied_pairs))
    (BASE / "results/numerical_diagnostics.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
