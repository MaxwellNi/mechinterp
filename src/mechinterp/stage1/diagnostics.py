from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.svm import LinearSVC

from .bias import combined_bias_score, scaled_bias_score, sigmoid
from .config import copy_config_snapshot, load_config
from .io import append_run_log, read_pairs_jsonl, write_csv, write_json, write_jsonl
from .schemas import OR_PRESENT, Pair
from .tokenization import style_feature_dict


def scenario_rows(pairs: Sequence[Pair]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for pair in pairs:
        for scenario in [pair.present, pair.absent]:
            rows.append(
                {
                    "scenario_id": scenario.scenario_id,
                    "pair_id": pair.pair_id,
                    "label": 1 if scenario.label == OR_PRESENT else 0,
                    "label_name": scenario.label,
                    "text": scenario.text,
                    "domain": scenario.domain,
                    "failure_mode": pair.absent.failure_mode,
                    "template_id": scenario.template_id,
                    "generator_id": scenario.generator_id,
                    "prompt_id": scenario.prompt_id,
                    "subset": pair.subset,
                }
            )
    return rows


def _group_splits(rows: Sequence[Dict[str, Any]], folds: int) -> List[Tuple[np.ndarray, np.ndarray]]:
    groups = np.array([row["pair_id"] for row in rows])
    unique_groups = sorted(set(groups.tolist()))
    if len(unique_groups) < 2:
        all_idx = np.arange(len(rows))
        return [(all_idx, all_idx)]
    n_splits = min(max(2, int(folds)), len(unique_groups))
    labels = np.array([row["label"] for row in rows])
    placeholder = np.zeros((len(rows), 1))
    return list(GroupKFold(n_splits=n_splits).split(placeholder, labels, groups))


def _metrics(y_true: Sequence[int], y_pred: Sequence[int], scores: Sequence[float]) -> Dict[str, Any]:
    y_true_arr = np.asarray(y_true)
    y_pred_arr = np.asarray(y_pred)
    score_arr = np.asarray(scores, dtype=float)
    auc = None
    if len(set(y_true_arr.tolist())) > 1:
        auc = float(roc_auc_score(y_true_arr, score_arr))
    return {
        "accuracy": float(accuracy_score(y_true_arr, y_pred_arr)),
        "auc": auc,
        "f1": float(f1_score(y_true_arr, y_pred_arr, zero_division=0)),
    }


def _top_features(feature_names: Sequence[str], weights: Sequence[float], top_k: int) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    pairs = [(feature_names[index], float(weight)) for index, weight in enumerate(weights)]
    positive = sorted(pairs, key=lambda item: item[1], reverse=True)[:top_k]
    negative = sorted(pairs, key=lambda item: item[1])[:top_k]
    return (
        [{"feature": feature, "weight": weight} for feature, weight in positive],
        [{"feature": feature, "weight": weight} for feature, weight in negative],
    )


def _fit_tfidf_lr(rows: Sequence[Dict[str, Any]], config: Dict[str, Any]) -> Dict[str, Any]:
    texts = [row["text"] for row in rows]
    labels = np.array([row["label"] for row in rows])
    splits = _group_splits(rows, config.get("diagnostics", {}).get("cv_folds", 5))
    all_true: List[int] = []
    all_pred: List[int] = []
    all_score: List[float] = []
    fold_rows: List[Dict[str, Any]] = []
    for fold, (train_idx, test_idx) in enumerate(splits):
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, lowercase=True)
        classifier = LogisticRegression(max_iter=2000, solver="liblinear")
        train_texts = [texts[index] for index in train_idx]
        test_texts = [texts[index] for index in test_idx]
        X_train = vectorizer.fit_transform(train_texts)
        X_test = vectorizer.transform(test_texts)
        classifier.fit(X_train, labels[train_idx])
        probs = classifier.predict_proba(X_test)[:, 1]
        preds = (probs >= 0.5).astype(int)
        fold_metric = _metrics(labels[test_idx], preds, probs)
        fold_metric.update({"model_name": "tfidf_logistic_regression", "split_name": f"group_cv_fold_{fold}"})
        fold_rows.append(fold_metric)
        all_true.extend(labels[test_idx].tolist())
        all_pred.extend(preds.tolist())
        all_score.extend(probs.tolist())
    aggregate = _metrics(all_true, all_pred, all_score)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, lowercase=True)
    X_all = vectorizer.fit_transform(texts)
    classifier = LogisticRegression(max_iter=2000, solver="liblinear")
    classifier.fit(X_all, labels)
    pos, neg = _top_features(vectorizer.get_feature_names_out(), classifier.coef_[0], config.get("diagnostics", {}).get("report_top_k_tokens", 50))
    return {"metrics": aggregate, "fold_metrics": fold_rows, "vectorizer": vectorizer, "classifier": classifier, "top_positive": pos, "top_negative": neg}


def _fit_tfidf_svm(rows: Sequence[Dict[str, Any]], config: Dict[str, Any]) -> Dict[str, Any]:
    texts = [row["text"] for row in rows]
    labels = np.array([row["label"] for row in rows])
    splits = _group_splits(rows, config.get("diagnostics", {}).get("cv_folds", 5))
    all_true: List[int] = []
    all_pred: List[int] = []
    all_score: List[float] = []
    fold_rows: List[Dict[str, Any]] = []
    for fold, (train_idx, test_idx) in enumerate(splits):
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, lowercase=True)
        classifier = LinearSVC(dual="auto", max_iter=5000)
        X_train = vectorizer.fit_transform([texts[index] for index in train_idx])
        X_test = vectorizer.transform([texts[index] for index in test_idx])
        classifier.fit(X_train, labels[train_idx])
        scores = classifier.decision_function(X_test)
        preds = (scores >= 0).astype(int)
        fold_metric = _metrics(labels[test_idx], preds, scores)
        fold_metric.update({"model_name": "tfidf_linear_svm", "split_name": f"group_cv_fold_{fold}"})
        fold_rows.append(fold_metric)
        all_true.extend(labels[test_idx].tolist())
        all_pred.extend(preds.tolist())
        all_score.extend(scores.tolist())
    aggregate = _metrics(all_true, all_pred, all_score)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, lowercase=True)
    X_all = vectorizer.fit_transform(texts)
    classifier = LinearSVC(dual="auto", max_iter=5000)
    classifier.fit(X_all, labels)
    pos, neg = _top_features(vectorizer.get_feature_names_out(), classifier.coef_[0], config.get("diagnostics", {}).get("report_top_k_tokens", 50))
    return {"metrics": aggregate, "fold_metrics": fold_rows, "vectorizer": vectorizer, "classifier": classifier, "top_positive": pos, "top_negative": neg}


def _fit_style_lr(rows: Sequence[Dict[str, Any]], config: Dict[str, Any]) -> Dict[str, Any]:
    features = [style_feature_dict(row["text"]) for row in rows]
    labels = np.array([row["label"] for row in rows])
    splits = _group_splits(rows, config.get("diagnostics", {}).get("cv_folds", 5))
    all_true: List[int] = []
    all_pred: List[int] = []
    all_score: List[float] = []
    fold_rows: List[Dict[str, Any]] = []
    for fold, (train_idx, test_idx) in enumerate(splits):
        vectorizer = DictVectorizer(sparse=True)
        classifier = LogisticRegression(max_iter=2000, solver="liblinear")
        X_train = vectorizer.fit_transform([features[index] for index in train_idx])
        X_test = vectorizer.transform([features[index] for index in test_idx])
        classifier.fit(X_train, labels[train_idx])
        probs = classifier.predict_proba(X_test)[:, 1]
        preds = (probs >= 0.5).astype(int)
        fold_metric = _metrics(labels[test_idx], preds, probs)
        fold_metric.update({"model_name": "style_logistic_regression", "split_name": f"group_cv_fold_{fold}"})
        fold_rows.append(fold_metric)
        all_true.extend(labels[test_idx].tolist())
        all_pred.extend(preds.tolist())
        all_score.extend(probs.tolist())
    aggregate = _metrics(all_true, all_pred, all_score)
    vectorizer = DictVectorizer(sparse=True)
    X_all = vectorizer.fit_transform(features)
    classifier = LogisticRegression(max_iter=2000, solver="liblinear")
    classifier.fit(X_all, labels)
    pos, neg = _top_features(vectorizer.get_feature_names_out(), classifier.coef_[0], config.get("diagnostics", {}).get("report_top_k_tokens", 50))
    return {"metrics": aggregate, "fold_metrics": fold_rows, "vectorizer": vectorizer, "classifier": classifier, "top_positive": pos, "top_negative": neg}


def _sparse_contributions(row, feature_names: Sequence[str], weights: Sequence[float], top_k: int = 8) -> List[Dict[str, Any]]:
    coo = row.tocoo()
    contributions = []
    for _, col, value in zip(coo.row, coo.col, coo.data):
        contributions.append({"feature": feature_names[col], "contribution": float(value * weights[col])})
    contributions.sort(key=lambda item: abs(item["contribution"]), reverse=True)
    return contributions[:top_k]


def compute_pair_bias_scores(pairs: Sequence[Pair], lr_model: Dict[str, Any], style_model: Dict[str, Any]) -> List[Dict[str, Any]]:
    lr_vectorizer = lr_model["vectorizer"]
    lr_classifier = lr_model["classifier"]
    style_vectorizer = style_model["vectorizer"]
    style_classifier = style_model["classifier"]
    token_features = lr_vectorizer.get_feature_names_out()
    token_weights = lr_classifier.coef_[0]
    style_features = style_vectorizer.get_feature_names_out()
    style_weights = style_classifier.coef_[0]
    rows: List[Dict[str, Any]] = []
    for pair in pairs:
        present_text = pair.present.text
        absent_text = pair.absent.text
        present_lr_row = lr_vectorizer.transform([present_text])
        absent_lr_row = lr_vectorizer.transform([absent_text])
        present_style_row = style_vectorizer.transform([style_feature_dict(present_text)])
        absent_style_row = style_vectorizer.transform([style_feature_dict(absent_text)])
        present_prob = float(lr_classifier.predict_proba(present_lr_row)[0, 1])
        absent_prob = float(lr_classifier.predict_proba(absent_lr_row)[0, 1])
        present_style_prob = float(style_classifier.predict_proba(present_style_row)[0, 1])
        absent_style_prob = float(style_classifier.predict_proba(absent_style_row)[0, 1])
        lexical_bias = scaled_bias_score(present_prob, absent_prob)
        style_bias = scaled_bias_score(present_style_prob, absent_style_prob)
        combined = combined_bias_score(lexical_bias, style_bias)
        rows.append(
            {
                "pair_id": pair.pair_id,
                "domain": pair.present.domain,
                "failure_mode": pair.absent.failure_mode,
                "present_template_id": pair.present.template_id,
                "absent_template_id": pair.absent.template_id,
                "generator_id": pair.present.generator_id,
                "prompt_id": pair.present.prompt_id,
                "subset": pair.subset,
                "present_pred_prob": present_prob,
                "absent_pred_prob": absent_prob,
                "present_style_pred_prob": present_style_prob,
                "absent_style_pred_prob": absent_style_prob,
                "lexical_bias_score": lexical_bias,
                "style_bias_score": style_bias,
                "combined_bias_score": combined,
                "pair_correct_by_shallow_model": bool(present_prob >= 0.5 and absent_prob < 0.5),
                "top_token_contributions_present": _sparse_contributions(present_lr_row, token_features, token_weights),
                "top_token_contributions_absent": _sparse_contributions(absent_lr_row, token_features, token_weights),
                "style_feature_contributions": _sparse_contributions(present_style_row, style_features, style_weights),
            }
        )
    rows.sort(key=lambda row: row["combined_bias_score"], reverse=True)
    return rows


def _feature_rows(model_name: str, positive: Sequence[Dict[str, Any]], negative: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows = []
    for rank, row in enumerate(positive, start=1):
        rows.append({"model_name": model_name, "direction": "OR_PRESENT", "rank": rank, "feature": row["feature"], "weight": row["weight"]})
    for rank, row in enumerate(negative, start=1):
        rows.append({"model_name": model_name, "direction": "OR_ABSENT", "rank": rank, "feature": row["feature"], "weight": row["weight"]})
    return rows


def evaluate_models(pairs: Sequence[Pair], config: Dict[str, Any], dataset_version: str = "V3_audited++") -> Dict[str, Any]:
    rows = scenario_rows(pairs)
    if len(rows) < 4 or len({row["label"] for row in rows}) < 2:
        return {"dataset_version": dataset_version, "n_pairs": len(pairs), "n_scenarios": len(rows), "model_metrics": {}, "pair_bias_scores": [], "warning": "not enough data for shallow diagnostics"}
    lr = _fit_tfidf_lr(rows, config)
    svm = _fit_tfidf_svm(rows, config)
    style = _fit_style_lr(rows, config)
    pair_scores = compute_pair_bias_scores(pairs, lr, style)
    model_metrics = {
        "tfidf_logistic_regression": lr["metrics"],
        "tfidf_linear_svm": svm["metrics"],
        "style_logistic_regression": style["metrics"],
    }
    fold_metrics = lr["fold_metrics"] + svm["fold_metrics"] + style["fold_metrics"]
    return {
        "dataset_version": dataset_version,
        "n_pairs": len(pairs),
        "n_scenarios": len(rows),
        "model_metrics": model_metrics,
        "fold_metrics": fold_metrics,
        "top_features": {
            "tfidf_logistic_regression": {"positive": lr["top_positive"], "negative": lr["top_negative"]},
            "tfidf_linear_svm": {"positive": svm["top_positive"], "negative": svm["top_negative"]},
            "style_logistic_regression": {"positive": style["top_positive"], "negative": style["top_negative"]},
        },
        "pair_bias_scores": pair_scores,
        "artifact_interpretation": "High shallow scores indicate lexical or surface-form cues that may contaminate downstream OR directions; inspect top features and high-bias pairs before claiming construct isolation.",
    }


def _write_markdown(summary: Dict[str, Any], output_path: str | Path) -> None:
    lines = ["# Stage 1 Shallow Diagnostic Report", "", f"Dataset version: {summary.get('dataset_version')}", f"Pairs: {summary.get('n_pairs')}", "", "## Model Metrics", ""]
    for model_name, metrics in summary.get("model_metrics", {}).items():
        lines.append(f"- {model_name}: accuracy={metrics.get('accuracy'):.4f}, auc={metrics.get('auc')}, f1={metrics.get('f1'):.4f}")
    lines.extend(["", "## Top OR-Present Tokens", ""])
    for row in summary.get("top_features", {}).get("tfidf_logistic_regression", {}).get("positive", [])[:20]:
        lines.append(f"- {row['feature']}: {row['weight']:.6f}")
    lines.extend(["", "## Top OR-Absent Tokens", ""])
    for row in summary.get("top_features", {}).get("tfidf_logistic_regression", {}).get("negative", [])[:20]:
        lines.append(f"- {row['feature']}: {row['weight']:.6f}")
    lines.extend(["", "## Top Biased Pairs", ""])
    for row in summary.get("pair_bias_scores", [])[:20]:
        lines.append(
            f"- {row['pair_id']}: score={row['combined_bias_score']:.4f}, domain={row['domain']}, failure={row['failure_mode']}, templates={row['present_template_id']} / {row['absent_template_id']}"
        )
    lines.extend(["", "## Interpretation", "", summary.get("artifact_interpretation", "")])
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_diagnostic_outputs(summary: Dict[str, Any], output_dir: str | Path) -> None:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    pair_scores = summary.get("pair_bias_scores", [])
    summary_without_pair_details = dict(summary)
    summary_without_pair_details["pair_bias_scores"] = pair_scores[:25]
    write_json(summary_without_pair_details, output / "diagnostic_summary.json")
    write_jsonl(pair_scores, output / "pair_bias_scores.jsonl")
    top = summary.get("top_features", {})
    write_csv(_feature_rows("tfidf_logistic_regression", top.get("tfidf_logistic_regression", {}).get("positive", []), top.get("tfidf_logistic_regression", {}).get("negative", [])), output / "top_tokens_tfidf_lr.csv")
    write_csv(_feature_rows("tfidf_linear_svm", top.get("tfidf_linear_svm", {}).get("positive", []), top.get("tfidf_linear_svm", {}).get("negative", [])), output / "top_tokens_tfidf_svm.csv")
    write_csv(_feature_rows("style_logistic_regression", top.get("style_logistic_regression", {}).get("positive", []), top.get("style_logistic_regression", {}).get("negative", [])), output / "style_feature_weights.csv")
    write_csv(summary.get("fold_metrics", []), output / "shallow_metrics_by_split.csv")
    _write_markdown(summary, output / "diagnostic_report.md")


def run_diagnostics(
    config_path: str | Path,
    input_path: str | Path,
    audit_path: str | Path | None = None,
    output_dir: str | Path | None = None,
    dataset_version: str = "V3_audited++",
) -> Dict[str, Any]:
    config = load_config(config_path)
    output_dir = output_dir or config.get("diagnostics", {}).get("output_dir", "data/stage1/diagnostics")
    pairs = read_pairs_jsonl(input_path)
    summary = evaluate_models(pairs, config, dataset_version=dataset_version)
    summary["audit_path"] = str(audit_path) if audit_path else None
    write_diagnostic_outputs(summary, output_dir)
    copy_config_snapshot(config_path, output_dir)
    append_run_log({"command": "diagnose", "input": str(input_path), "audit": str(audit_path) if audit_path else None, "output_dir": str(output_dir), "n_pairs": len(pairs)})
    return summary
