#!/usr/bin/env python3
"""
main.py
-------
Compliance Automation Tool — CLI entry point.

Usage:
    python main.py --config sample_configs/noncompliant_config.json
    python main.py --config myconfig.yaml --output-dir out --formats json,markdown,html
    python main.py --config myconfig.json --min-score 80   # exit code 1 if below threshold

Loads a system configuration (JSON or YAML), checks it against the
security rules defined in rules.py, and produces a pass/fail report,
a compliance score, and remediation recommendations.
"""

import argparse
import json
import sys
from pathlib import Path

from rules import evaluate_config
from report import (
    compute_score,
    render_console,
    render_json,
    render_markdown,
    render_html,
)


def load_config(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()

    if suffix in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore
        except ImportError:
            print(
                "This is a YAML file, but PyYAML isn't installed.\n"
                "Install it with:  pip install pyyaml\n"
                "...or provide a .json config instead.",
                file=sys.stderr,
            )
            sys.exit(2)
        return yaml.safe_load(text)

    # default: JSON
    return json.loads(text)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Compliance Automation Tool — check a system config against security requirements."
    )
    parser.add_argument(
        "--config", "-c", required=True, type=Path,
        help="Path to the system configuration file (.json, .yaml, or .yml)",
    )
    parser.add_argument(
        "--system-name", default=None,
        help="Friendly name for the system being checked (default: config filename)",
    )
    parser.add_argument(
        "--output-dir", "-o", type=Path, default=None,
        help="Directory to write report files into (json/markdown/html). "
             "If omitted, only the console report is printed.",
    )
    parser.add_argument(
        "--formats", default="json,markdown,html",
        help="Comma-separated list of report files to write when --output-dir is set. "
             "Choices: json,markdown,html (default: all three)",
    )
    parser.add_argument(
        "--min-score", type=float, default=None,
        help="If set, exit with status code 1 when the severity-weighted score "
             "falls below this percentage (useful in CI pipelines).",
    )
    parser.add_argument(
        "--no-console", action="store_true",
        help="Suppress the console report (useful when only file output is wanted).",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    if not args.config.exists():
        print(f"Config file not found: {args.config}", file=sys.stderr)
        return 2

    config = load_config(args.config)
    system_name = args.system_name or args.config.stem

    results = evaluate_config(config)
    score = compute_score(results)

    if not args.no_console:
        print(render_console(results, score, system_name))

    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        formats = {f.strip().lower() for f in args.formats.split(",") if f.strip()}

        if "json" in formats:
            out = args.output_dir / f"{system_name}_compliance_report.json"
            out.write_text(render_json(results, score, system_name), encoding="utf-8")
            print(f"Wrote {out}")

        if "markdown" in formats:
            out = args.output_dir / f"{system_name}_compliance_report.md"
            out.write_text(render_markdown(results, score, system_name), encoding="utf-8")
            print(f"Wrote {out}")

        if "html" in formats:
            out = args.output_dir / f"{system_name}_compliance_report.html"
            out.write_text(render_html(results, score, system_name), encoding="utf-8")
            print(f"Wrote {out}")

    if args.min_score is not None and score["severity_weighted_score_pct"] < args.min_score:
        print(
            f"\nFAILED: severity-weighted score {score['severity_weighted_score_pct']}% "
            f"is below required minimum {args.min_score}%",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
