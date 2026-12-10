#!/usr/bin/env python3
"""Reproducible milestone aggregation for the LNCS manuscript."""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "utils"))

from utils.baselines import llm_direct

LABELS = (
    "ket_luan_duoc",
    "bi_bac",
    "chua_du_can_cu",
    "khong_tra_loi",
)


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def load_questions(split: str) -> list[dict]:
    if split == "dev":
        data = load_json(ROOT / "data" / "eval_dev" / "blld_questions.json")
        return data["cau_hoi"]
    path = ROOT / "data" / "heldout" / "blld_heldout.jsonl"
    return load_jsonl(path)


def gold_by_id(rows: list[dict]) -> dict[str, str]:
    return {row["id"]: row["dap_an"] for row in rows}


def accuracy(predictions: list[dict], gold: dict[str, str]) -> dict:
    correct = sum(gold[row["id"]] == row["predicted_verdict"]
                  for row in predictions)
    return {
        "correct": correct,
        "total": len(predictions),
        "accuracy": round(correct / len(predictions) * 100, 1),
    }


def per_label(predictions: list[dict], gold: dict[str, str]) -> list[dict]:
    output = []
    for label in LABELS:
        support = sum(value == label for value in gold.values())
        predicted = sum(row["predicted_verdict"] == label for row in predictions)
        true_positive = sum(
            gold[row["id"]] == label and row["predicted_verdict"] == label
            for row in predictions
        )
        precision = true_positive / predicted if predicted else None
        recall = true_positive / support if support else None
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision is not None and recall is not None
            and precision + recall
            else None
        )
        output.append({
            "label": label,
            "support": support,
            "precision": None if precision is None else round(precision * 100, 1),
            "recall": None if recall is None else round(recall * 100, 1),
            "f1": None if f1 is None else round(f1 * 100, 1),
        })
    return output


def exact_mcnemar(ns: dict[str, str], direct: dict[str, str],
                  gold: dict[str, str]) -> dict:
    b = sum(gold[item_id] == direct[item_id] and gold[item_id] != ns[item_id]
            for item_id in gold)
    c = sum(gold[item_id] != direct[item_id] and gold[item_id] == ns[item_id]
            for item_id in gold)
    n = b + c
    if n:
        low = min(b, c)
        p = min(1.0, 2 * sum(math.comb(n, k) for k in range(low + 1))
                / (2 ** n))
    else:
        p = 1.0
    return {"b": b, "c": c, "discordant": n, "p": p}


def direct_dev_predictions() -> dict[str, str]:
    report = load_json(ROOT / "results" / "baseline_direct_blld_questions.json")
    return {row["id"]: row["verdict"] for row in report["results"]}


def direct_heldout_replay() -> dict | None:
    path = ROOT / "data" / "heldout" / "blld_heldout.jsonl"
    for provider in ("env_llm", "llm_client"):
        try:
            summary = llm_direct.run_batch(
                path, "replay", None, False, provider
            )
        except Exception:
            continue
        if summary["cache_hits"] == summary["total"] and summary["total"]:
            report = ROOT / "results" / f"baseline_direct_heldout_replay.json"
            report.write_text(json.dumps(summary, ensure_ascii=False),
                              encoding="utf-8")
            return summary
    return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("dev", "heldout"), required=True)
    parser.add_argument("--ns-predictions", nargs="+", required=True)
    parser.add_argument("--mode",
                        choices=("replay", "cache_or_live"),
                        default="replay")
    args = parser.parse_args(argv)

    questions = load_questions(args.split)
    gold = gold_by_id(questions)
    prediction_paths = [ROOT / value for value in args.ns_predictions]
    ns_runs = [load_jsonl(path) for path in prediction_paths]

    if args.split == "dev":
        if len(ns_runs) != 1:
            print("Dev-34 requires exactly one NS prediction file",
                  file=sys.stderr)
            return 1
        predictions = ns_runs[0]
        metrics = accuracy(predictions, gold)
        ns_map = {row["id"]: row["predicted_verdict"] for row in predictions}
        direct = direct_dev_predictions()
        result = {
            "split": "dev",
            "neuro_symbolic": {
                **metrics,
                "per_label": per_label(predictions, gold),
            },
            "direct_llm": {
                **accuracy([
                    {"id": item_id, "predicted_verdict": verdict}
                    for item_id, verdict in direct.items()
                ], gold),
            },
            "mcnemar": exact_mcnemar(ns_map, direct, gold),
        }
        print(json.dumps(result, ensure_ascii=False))
        return 0

    if len(ns_runs) != 3:
        print("Heldout-30 requires exactly three NS prediction files",
              file=sys.stderr)
        return 1

    run_metrics = [accuracy(rows, gold) for rows in ns_runs]
    accuracies = [row["accuracy"] / 100 for row in run_metrics]
    votes = {item_id: [] for item_id in gold}
    for rows in ns_runs:
        for row in rows:
            votes[row["id"]].append(row["predicted_verdict"])
    majority_correct = sum(
        gold[item_id] == Counter(choices).most_common(1)[0][0]
        for item_id, choices in votes.items()
    )

    direct_summary = direct_heldout_replay()
    direct_metrics = None
    mcnemar = None
    if direct_summary is not None:
        direct_metrics = {
            "correct": direct_summary["correct"],
            "total": direct_summary["total"],
            "accuracy": round(direct_summary["accuracy"] * 100, 1),
        }

    result = {
        "split": "heldout",
        "mode": "replay",
        "neuro_symbolic": {
            "runs": run_metrics,
            "mean": round(statistics.mean(accuracies) * 100, 1),
            "population_std": round(statistics.pstdev(accuracies) * 100, 1),
            "majority_correct": majority_correct,
            "majority_total": len(gold),
            "majority_accuracy": round(majority_correct / len(gold) * 100, 1),
        },
        "direct_llm": direct_metrics,
        "mcnemar": mcnemar,
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
