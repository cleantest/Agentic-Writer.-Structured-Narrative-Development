"""
Compute evaluation metrics from a saved experiment JSONL file.

Reads logs/experiments/<experiment_id>.jsonl, computes metrics for every
record, and writes results to:
  logs/experiments/<experiment_id>_metrics.jsonl
  logs/experiments/<experiment_id>_metrics.csv

Usage (from backend/):
    .\venv\Scripts\python.exe -m evaluation.compute_metrics --experiment-id run_01
    .\venv\Scripts\python.exe -m evaluation.compute_metrics --file logs/experiments/run_01.jsonl
"""

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.metrics import compute_metrics, MetricResult

LOGS_DIR = Path(__file__).parent.parent / "logs" / "experiments"

CSV_FIELDS = [
    "experiment_id", "prompt_id", "system_name", "model_name", "text_field",
    "flesch_reading_ease", "flesch_kincaid_grade", "avg_sentence_length",
    "word_count", "sentence_count", "paragraph_count",
    "seed_to_scene_similarity", "outline_to_scene_similarity",
    "revision_request_to_revised_sim", "errors",
]


def _write_jsonl(path: Path, entry: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        if write_header:
            writer.writeheader()
        writer.writerows(rows)


def run(input_path: Path) -> None:
    if not input_path.exists():
        print(f"File not found: {input_path}")
        sys.exit(1)

    stem = input_path.stem  # e.g. "run_01"
    jsonl_out = input_path.parent / f"{stem}_metrics.jsonl"
    csv_out = input_path.parent / f"{stem}_metrics.csv"

    # clear existing metric files so re-runs are clean
    jsonl_out.unlink(missing_ok=True)
    csv_out.unlink(missing_ok=True)

    print(f"Input  : {input_path}")
    print(f"JSONL  : {jsonl_out}")
    print(f"CSV    : {csv_out}\n")

    total_records = 0
    total_metrics = 0
    csv_rows = []

    with open(input_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            total_records += 1

            metric_results: list[MetricResult] = compute_metrics(record)

            for mr in metric_results:
                d = mr.to_dict()
                _write_jsonl(jsonl_out, d)
                csv_rows.append(d)
                total_metrics += 1

            label = f"{record.get('system_name', '?')} / {record.get('prompt_id', '?')}"
            fields_done = [mr.text_field for mr in metric_results]
            print(f"  {label:55s}  {fields_done}")

    if csv_rows:
        _write_csv(csv_out, csv_rows)

    print(f"\nProcessed {total_records} records → {total_metrics} metric entries")
    print(f"  JSONL  → {jsonl_out}")
    print(f"  CSV    → {csv_out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute metrics from experiment JSONL output")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--experiment-id", type=str, help="Experiment ID (looks in logs/experiments/)")
    group.add_argument("--file", type=str, help="Direct path to a JSONL file")
    args = parser.parse_args()

    if args.experiment_id:
        input_path = LOGS_DIR / f"{args.experiment_id}.jsonl"
    else:
        input_path = Path(args.file)

    run(input_path)


if __name__ == "__main__":
    main()
