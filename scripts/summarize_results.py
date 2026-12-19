"""Print P1 latency comparisons from the recorded normal runs, without EZKL."""
import json
from pathlib import Path


def main():
    source = Path(__file__).resolve().parents[1] / "metrics" / "advanced_experiments.json"
    records = json.loads(source.read_text(encoding="utf-8"))
    normal = [r for r in records if r["experiment"].startswith("P1_") and r["fault_at"] is None]
    if not normal:
        raise SystemExit("No normal P1 records found.")
    print("Slices   Target   Verified     E2E (ms)   Reduction vs full")
    for count in sorted({r["num_slices"] for r in normal}):
        runs = [r for r in normal if r["num_slices"] == count]
        full = [r["e2e_latency_ms"] for r in runs if len(r["verified_slices"]) == count]
        if len(full) != 1 or full[0] <= 0:
            raise SystemExit(f"Expected one positive full baseline for {count} slices.")
        for r in sorted(runs, key=lambda x: x["verify_ratio"], reverse=True):
            actual = len(r["verified_slices"])
            latency = r["e2e_latency_ms"]
            reduction = 1 - latency / full[0]
            print(f"{count:>6}   {r['verify_ratio']:>6.0%}   {actual:>5}/{count:<2}   "
                  f"{latency:>10,.2f}   {reduction:>9.2%}")


if __name__ == "__main__":
    main()
