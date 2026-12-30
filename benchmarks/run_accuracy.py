"""Evaluate toolschema-doctor diff accuracy against the versioned multi-provider corpus."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from toolschema_doctor import diff_tools, load_tools_from_paths  # noqa: E402

CORPUS_DIR = Path(__file__).resolve().parent / "corpus"
RESULTS_DIR = Path(__file__).resolve().parent / "results"
CLASSES = ("compatible", "breaking", "inconclusive")


def summarize_classifications(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a 3x3 confusion matrix and classification metrics from evaluated cases."""
    matrix: dict[str, dict[str, int]] = {
        expected: {predicted: 0 for predicted in CLASSES} for expected in CLASSES
    }
    location_hits = 0

    for rec in records:
        expected = rec["expected"]
        predicted = rec["predicted"]
        if expected not in matrix or predicted not in matrix[expected]:
            raise ValueError(
                f"Unsupported classification label pair: {expected!r} -> {predicted!r}"
            )
        matrix[expected][predicted] += 1
        if rec.get("matched_location"):
            location_hits += 1

    tp = matrix["breaking"]["breaking"]
    false_compatible = matrix["breaking"]["compatible"]
    fn_strict = matrix["breaking"]["compatible"] + matrix["breaking"]["inconclusive"]
    fp = matrix["compatible"]["breaking"] + matrix["inconclusive"]["breaking"]
    tn = matrix["compatible"]["compatible"]
    conservative_inconclusive = matrix["compatible"]["inconclusive"]
    unsupported_expected = sum(matrix["inconclusive"].values())
    unsupported_detected = matrix["inconclusive"]["inconclusive"]

    total_cases = len(records)
    predicted_breaking = tp + fp
    expected_breaking = sum(matrix["breaking"].values())
    predicted_inconclusive = sum(matrix[exp]["inconclusive"] for exp in CLASSES)

    breaking_precision = tp / predicted_breaking if predicted_breaking else 1.0
    breaking_recall = tp / expected_breaking if expected_breaking else 1.0
    false_compatible_rate = false_compatible / expected_breaking if expected_breaking else 0.0
    inconclusive_rate = predicted_inconclusive / total_cases if total_cases else 0.0
    analysis_coverage = (total_cases - predicted_inconclusive) / total_cases if total_cases else 1.0
    f1 = (
        2 * breaking_precision * breaking_recall / (breaking_precision + breaking_recall)
        if (breaking_precision + breaking_recall)
        else 0.0
    )
    loc_denom = tp + unsupported_detected
    location_accuracy = location_hits / loc_denom if loc_denom else 1.0

    return {
        "confusion_matrix": matrix,
        "true_positives": tp,
        "false_positives": fp,
        "true_negatives": tn,
        "false_negatives": fn_strict,
        "false_compatible": false_compatible,
        "conservative_inconclusive": conservative_inconclusive,
        "precision": round(breaking_precision, 4),
        "recall": round(breaking_recall, 4),
        "breaking_precision": round(breaking_precision, 4),
        "breaking_recall": round(breaking_recall, 4),
        "false_compatible_rate": round(false_compatible_rate, 4),
        "inconclusive_rate": round(inconclusive_rate, 4),
        "analysis_coverage": round(analysis_coverage, 4),
        "f1": round(f1, 4),
        "unsupported_expected": unsupported_expected,
        "unsupported_detected": unsupported_detected,
        "location_accuracy": round(location_accuracy, 4),
    }


def evaluate_corpus(corpus_dir: Path = CORPUS_DIR) -> dict[str, Any]:
    """Run ``diff_tools`` across all labeled corpus cases and compute 3-class metrics."""
    manifest = json.loads((corpus_dir / "expected_results.json").read_text(encoding="utf-8"))
    cases = manifest["cases"]
    per_case: list[dict[str, Any]] = []

    for case in cases:
        base_tools, base_diags = load_tools_from_paths([corpus_dir / case["baseline"]])
        cand_tools, cand_diags = load_tools_from_paths([corpus_dir / case["candidate"]])
        if base_diags or cand_diags:
            raise RuntimeError(
                f"Corpus case {case['id']} failed to load: {base_diags + cand_diags}"
            )

        t0 = time.perf_counter()
        report = diff_tools(
            base_tools,
            cand_tools,
            direction=case.get("direction", "input"),
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        if report.breaking_count > 0:
            predicted = "breaking"
        elif report.inconclusive_count > 0:
            predicted = "inconclusive"
        else:
            predicted = "compatible"

        expected = case["expected_classification"]
        matched_location = False

        if expected == "breaking" and predicted == "breaking":
            exp_code = case.get("expected_code")
            exp_tool = case.get("expected_tool")
            exp_path = case.get("expected_json_path")
            matched_location = any(
                c.severity == "breaking"
                and (exp_code is None or c.code == exp_code)
                and (exp_tool is None or c.tool_name == exp_tool)
                and (exp_path is None or c.json_path == exp_path)
                for c in report.changes
            )
        elif expected == "inconclusive" and predicted == "inconclusive":
            exp_tool = case.get("expected_tool")
            exp_path = case.get("expected_json_path")
            matched_location = any(
                c.code == "TSD110"
                and (exp_tool is None or c.tool_name == exp_tool)
                and (exp_path is None or c.json_path == exp_path)
                for c in report.changes
            )

        per_case.append(
            {
                "id": case["id"],
                "provider": case["provider"],
                "direction": case.get("direction", "input"),
                "expected": expected,
                "predicted": predicted,
                "matched_location": matched_location,
                "latency_ms": round(elapsed_ms, 3),
                "detected_codes": [c.code for c in report.changes],
            }
        )

    summary = summarize_classifications(per_case)
    return {
        "corpus_version": manifest.get("version", "1.0"),
        "total_cases": len(cases),
        "summary": summary,
        "cases": per_case,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run accuracy benchmark on real-world tool corpus."
    )
    parser.add_argument(
        "--write", action="store_true", help="Write results/accuracy_report.json"
    )
    args = parser.parse_args(argv)

    report = evaluate_corpus()
    if args.write:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        out_path = RESULTS_DIR / "accuracy_report.json"
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    s = report["summary"]
    cm = s["confusion_matrix"]
    print(f"Corpus cases:            {report['total_cases']}")
    print(f"Breaking precision:      {s['breaking_precision']:.2%}")
    print(f"Breaking recall:         {s['breaking_recall']:.2%}")
    print(f"False-compatible rate:   {s['false_compatible_rate']:.2%}")
    print(f"Inconclusive rate:       {s['inconclusive_rate']:.2%}")
    print(f"Analysis coverage:       {s['analysis_coverage']:.2%}")
    print(f"Conservative inconcl.:   {s['conservative_inconclusive']}")
    print(f"Unsupported (TSD110):    {s['unsupported_detected']}/{s['unsupported_expected']}")
    print(f"Location accuracy:       {s['location_accuracy']:.2%}")
    print("Confusion matrix (expected -> predicted):")
    for exp in CLASSES:
        print(f"  {exp:<13} {cm[exp]}")

    off_diagonal = sum(
        cm[exp][pred] for exp in CLASSES for pred in CLASSES if exp != pred
    )
    return 0 if off_diagonal == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
