"""CLI entrypoint for generating a read-only review HTML preview.

Usage:
    python -m adops_agent.ui
    python -m adops_agent.ui --log path/to/diagnosis_log.jsonl
    python -m adops_agent.ui --output path/to/output.html
    python -m adops_agent.ui --title "Custom Title"

By default, generates a review preview from the deterministic demo summary
(no real API calls, no LLM). Use --log to display records from a T051
diagnosis log JSONL file instead.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from adops_agent.demo import build_demo_summary
from adops_agent.ui.review_html import generate_review_html


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="adops_agent.ui",
        description="Generate a read-only HTML review preview of diagnosis results.",
    )
    parser.add_argument(
        "--log",
        type=str,
        default=None,
        help="Path to a diagnosis log JSONL file (from T051). If omitted, uses deterministic demo summary.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="review_preview.html",
        help="Output HTML file path. Defaults to review_preview.html in the current directory.",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Custom page title for the HTML preview.",
    )
    args = parser.parse_args(argv)

    demo_summary = None
    log_path = None

    if args.log:
        log_path = args.log
    else:
        print("No --log specified; using deterministic demo summary (no API calls).", file=sys.stderr)
        demo_summary = build_demo_summary(verbose=False)

    html_content = generate_review_html(
        diagnosis_log_path=log_path,
        demo_summary=demo_summary,
        title=args.title,
    )

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_content, encoding="utf-8")

    print(f"Review preview written to: {output_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())