"""
Example 03: Generate a static HTML review preview.

This script generates a read-only HTML file that displays diagnosis
results in a browser. No server or JavaScript is required.
No real API calls, no action execution.

Usage:
    python examples/03_generate_html_preview.py --output review_preview.html
    python examples/03_generate_html_preview.py              # generates to temp file
"""

import argparse
import os
import sys
import tempfile

from adops_agent.ui.review_html import generate_review_html


def main():
    parser = argparse.ArgumentParser(
        description="Generate a static HTML review preview"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output HTML file path (default: temp file)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("AdOps Diagnosis Agent — HTML Review Preview Generator")
    print("=" * 60)
    print()
    print("Generating HTML preview from deterministic demo summary...")
    print("No real API calls, no action execution.")
    print()

    html = generate_review_html()

    if args.output:
        output_path = args.output
    else:
        fd, output_path = tempfile.mkstemp(suffix=".html", prefix="adops_review_")
        os.close(fd)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"HTML review preview written to: {output_path}")
    print()
    print("Open this file in any browser to view the diagnosis summary.")
    print("The preview is read-only — no actions are executed.")
    print()
    print("IMPORTANT: This file is a generated artifact.")
    print("Do not commit generated HTML files to version control.")
    print()
    print("To clean up after viewing:")
    if args.output:
        print(f'    Remove-Item "{args.output}"')
    else:
        print(f'    Remove-Item "{output_path}"')


if __name__ == "__main__":
    main()