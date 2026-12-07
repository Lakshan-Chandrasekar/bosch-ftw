"""LogPulse Day 1 runner.  python run_day1.py [--max-lines N | --full]"""
import argparse
import time

from src import sentinel


def judges_block(title, rows):
    print(f"\n==== NUMBERS FOR THE JUDGES: {title} ====")
    for k, v in rows:
        print(f"  {k}: {v}")
    print("=" * 60)


def stage_a_numbers(s):
    e = s["eda"]
    return [
        ("Run", e["run"]),
        ("Lines read", f"{e['lines_read']:,}"),
        ("Parsed / quarantined", f"{e['parsed_lines']:,} / {e['quarantined_lines']:,} {e['quarantine_reasons']}"),
        ("Time range", f"{e['time_start']} -> {e['time_end']} ({e['time_range_days']} days)"),
        ("Train/test split at", f"{e['train_end']} (first 60% of time = train)"),
        ("Unique nodes", f"{e['unique_nodes']:,}"),
        ("Components", e["component_counts"]),
        ("Levels", e["level_counts"]),
        ("Error-like lines (FATAL/ERROR/SEVERE/FAILURE)", f"{e['error_like_lines']:,}"),
        ("Alert / normal lines (labels, evaluation only)", f"{e['alert_lines']:,} / {e['normal_lines']:,}"),
        ("Alert categories", e["alert_categories"]),
        ("FATAL lines / FATAL labelled normal", f"{e['fatal_lines']:,} / {e['fatal_labelled_normal']:,}"),
        ("Error-like lines labelled normal", f"{e['error_like_labelled_normal']:,}"),
        ("Alert lines that are NOT error-like", f"{e['alert_lines_not_error_like']:,}"),
        ("Drain3 templates", f"{e['templates']:,}"),
        ("Compression (lines per template)", e["compression_lines_per_template"]),
        ("5-min windows (empty) / train / test",
         f"{e['windows']:,} ({e['empty_windows']:,}) / {e['train_windows']:,} / {e['test_windows']:,}"),
    ]


def main():
    ap = argparse.ArgumentParser(description="LogPulse Day 1: BGL exploration and early warnings")
    ap.add_argument("--data", default="data/raw/BGL.log")
    ap.add_argument("--max-lines", type=int, default=500_000)
    ap.add_argument("--full", action="store_true", help="read the whole file")
    ap.add_argument("--out", default="outputs")
    args = ap.parse_args()

    t = time.time()
    s = sentinel.run(args.data, args.max_lines, args.full, args.out)
    print(f"Sentinel done in {time.time() - t:.1f}s")
    judges_block("Stage A (Sentinel: parsing, templates, windows, EDA)", stage_a_numbers(s))


if __name__ == "__main__":
    main()
