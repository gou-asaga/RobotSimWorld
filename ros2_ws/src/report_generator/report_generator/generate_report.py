from __future__ import annotations

import argparse
import json
from pathlib import Path


def generate_report(metrics_json: str | Path, output: str | Path) -> Path:
    metrics_path = Path(metrics_json)
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = "\n".join(f"| {key} | {value} |" for key, value in metrics.items())
    out.write_text(
        f"""# Simulation Report

Source metrics: `{metrics_path}`

| Metric | Value |
|---|---:|
{rows}
""",
        encoding="utf-8",
    )
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a Markdown report from metrics.json.")
    parser.add_argument("--metrics", required=True)
    parser.add_argument("--output", default="reports/latest/report.md")
    args = parser.parse_args(argv)
    print(generate_report(args.metrics, args.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

