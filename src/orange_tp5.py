"""Reproduit les etapes 4-6 du TP 5 avec l'API Orange 3.40 (memes defauts que les widgets)."""
import json, math, os, pickle, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from Orange.data import Table, Domain, ContinuousVariable, DiscreteVariable
from Orange.classification import LogisticRegressionLearner
from Orange.evaluation import TestOnTestData, AUC, CA, F1, Precision, Recall
from Orange.modelling import KNNLearner, TreeLearner, RandomForestLearner, GBLearner
from Orange.preprocess import Normalize
from Orange.widgets.data.owdatasampler import SampleRandomP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "transactions.csv")
REPORTS = os.path.join(ROOT, "reports")
MODELS = os.path.join(ROOT, "models")
os.makedirs(REPORTS, exist_ok=True)
os.makedirs(MODELS, exist_ok=True)


def load_table():
    raw = Table.from_file(CSV)
    attrs = []
    for var in raw.domain.attributes:
        if var.name == "fraude":
            continue
        if var.name == "nuit":
            attrs.append(DiscreteVariable("nuit", values=("0", "1")))
        else:
            attrs.append(ContinuousVariable(var.name))
    classe = DiscreteVariable("fraude", values=("0", "1"))
    domain = Domain(attrs, classe)
    rows = []
    col = {v.name: i for i, v in enumerate(raw.domain.variables)}
    for inst in raw:
        x = []
        for v in attrs:
            val = inst[col[v.name]]
            if v.name == "nuit":
                x.append("1" if float(val) >= 0.5 else "0")
            else:
                x.append(float(val))
        y = "1" if float(inst[col["fraude"]]) >= 0.5 else "0"
        rows.append(x + [y])
    return Table.from_list(domain, rows)


def split_orange(data, p=0.75, seed=42):
    remaining, sample = SampleRandomP(p, stratified=True, random_state=seed)(data)
    return data[sample], data[remaining]


def scores(res, names):
    target = 1
    rows = []
    for i, name in enumerate(names):
        rows.append({
            "Model": name,
            "AUC": float(AUC(res, target=target)[i]),
            "CA": float(CA(res)[i]),
            "F1": float(F1(res, target=target)[i]),
            "Prec": float(Precision(res, target=target)[i]),
            "Recall": float(Recall(res, target=target)[i]),
        })
    return rows


def print_table(title, rows):
    print(title)
    print("{:<22} {:>7} {:>7} {:>7} {:>7} {:>7}".format(
        "Model", "AUC", "CA", "F1", "Prec", "Recall"))
    for r in rows:
        print("{:<22} {:7.3f} {:7.3f} {:7.3f} {:7.3f} {:7.3f}".format(
            r["Model"], r["AUC"], r["CA"], r["F1"], r["Prec"], r["Recall"]))


def save_score_fig(path, title, rows):
    fig, ax = plt.subplots(figsize=(9.2, 3.2))
    ax.axis("off")
    ax.set_title(title, fontsize=12, pad=8)
    col_labels = ["Model", "AUC", "CA", "F1", "Prec", "Recall"]
    cell = []
    for r in rows:
        cell.append([
            r["Model"],
            "{:.3f}".format(r["AUC"]),
            "{:.3f}".format(r["CA"]),
            "{:.3f}".format(r["F1"]),
            "{:.3f}".format(r["Prec"]),
            "{:.3f}".format(r["Recall"]),
        ])
    table = ax.table(cellText=cell, colLabels=col_labels, loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)
    for (row, col), cell_obj in table.get_celld().items():
        if row == 0:
            cell_obj.set_facecolor("#3b6ea5")
            cell_obj.set_text_props(color="white", weight="bold")
        elif col == 0:
            cell_obj.set_text_props(ha="left")
        if row > 0 and col == 3:
            cell_obj.set_facecolor("#fff3bf")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def confusion(y_true, y_pred, path, title):
    cm = np.zeros((2, 2), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[int(t), int(p)] += 1
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["predit 0", "predit 1"])
    ax.set_yticklabels(["reel 0", "reel 1"])
    ax.set_title(title)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black",
                    fontsize=16, weight="bold")
    ax.set_xlabel("Prediction"); ax.set_ylabel("Reel")
    fig.colorbar(im, ax=ax, fraction=0.046)
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return cm


def main():
    data = load_table()
    print("instances", len(data), "features", len(data.domain.attributes),
          "target", data.domain.class_var.name, data.domain.class_var.values)
    train, test = split_orange(data)
    print("train", len(train), "test", len(test),
          "fraudes_test", int(sum(inst.get_class() == "1" for inst in test)))

    learners_avant = [
        LogisticRegressionLearner(),
        KNNLearner(),
        TreeLearner(),
        RandomForestLearner(n_estimators=10, random_state=0, min_samples_split=5),
        GBLearner(n_estimators=100, learning_rate=0.1, max_depth=3,
                  random_state=0, subsample=1.0, min_samples_split=2),
    ]
    names = ["Logistic Regression", "kNN", "Tree", "Random Forest", "Gradient Boosting"]
    res1 = TestOnTestData(train, test, learners_avant)
    rows1 = scores(res1, names)
    print_table("AVANT ameliorations (Test on test data, target=1)", rows1)
    save_score_fig(os.path.join(REPORTS, "orange_test_and_score_avant.png"),
                   "Orange - Test and Score (avant amelioration)", rows1)

    learners_apres = [
        LogisticRegressionLearner(),
        KNNLearner(preprocessors=[Normalize()]),
        TreeLearner(),
        RandomForestLearner(n_estimators=100, random_state=0, min_samples_split=5),
        GBLearner(n_estimators=100, learning_rate=0.1, max_depth=3,
                  random_state=0, subsample=1.0, min_samples_split=2),
    ]
    res2 = TestOnTestData(train, test, learners_apres)
    rows2 = scores(res2, names)
    print_table("APRES normalisation kNN + RF 100 arbres", rows2)
    save_score_fig(os.path.join(REPORTS, "orange_test_and_score_apres.png"),
                   "Orange - Test and Score (apres amelioration)", rows2)

    gb_idx = 4
    y_true = res2.actual.astype(int)
    y_pred = res2.predicted[gb_idx].astype(int)
    cm = confusion(y_true, y_pred,
                   os.path.join(REPORTS, "orange_confusion_gb.png"),
                   "Orange - Gradient Boosting (1250 tests)")
    print("matrice GB")
    print(cm)
    print("fraudes detectees", cm[1, 1], "manquées", cm[1, 0], "fausses alertes", cm[0, 1])

    model = learners_apres[gb_idx](train)
    pkcls = os.path.join(MODELS, "fraude-gb.pkcls")
    with open(pkcls, "wb") as f:
        pickle.dump(model, f)
    print("modele", pkcls, "octets", os.path.getsize(pkcls))

    out = {
        "avant": rows1,
        "apres": rows2,
        "confusion_gb": cm.tolist(),
        "n_train": len(train),
        "n_test": len(test),
    }
    with open(os.path.join(REPORTS, "orange_scores.json"), "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
