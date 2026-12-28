"""Live incident replay script for TRACE AI demos."""

from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path


def replay(
    source_dir: str | Path,
    live_dir: str | Path,
    delay: float = 0.5,
) -> Path:
    """Copy telemetry into live_dir, streaming logs.jsonl line-by-line and writing signal.json last."""
    src = Path(source_dir)
    dst = Path(live_dir)
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)

    for name in ("dependencies.json", "changes.json", "commits.json", "metrics.csv"):
        src_file = src / name
        if src_file.exists():
            shutil.copy2(src_file, dst / name)

    log_src = src / "logs.jsonl"
    if log_src.exists():
        log_dst = dst / "logs.jsonl"
        with log_src.open("r", encoding="utf-8") as fin, log_dst.open("w", encoding="utf-8") as fout:
            for line in fin:
                fout.write(line)
                fout.flush()
                if delay > 0:
                    time.sleep(delay)

    sig_src = src / "signal.json"
    if sig_src.exists():
        shutil.copy2(sig_src, dst / "signal.json")

    return dst


def main() -> int:
    parser = argparse.ArgumentParser(description="Replay an incident into live/ for demo.")
    parser.add_argument("source_dir", help="Source incident directory")
    parser.add_argument("--live", default="live/demo_01", help="Destination live directory")
    parser.add_argument("--delay", type=float, default=0.5, help="Delay between log lines in seconds")
    args = parser.parse_args()

    out = replay(args.source_dir, args.live, delay=args.delay)
    print(f"Replay complete: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
