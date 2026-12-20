#!/usr/bin/env python3
"""paragraphs.py - list headings, paragraphs, bullets, and table rows for review.

The linter prints the same list at the end of its text output. This script is for
when the lint cannot run, or when the list is wanted on its own.

Usage:
    python3 scripts/paragraphs.py <file.md> [--json]
"""

from __future__ import annotations

import argparse
import json
import re

from textcore import mask_markdown, parse_blocks, paragraph_blocks, read_source_file


def build_inventory(text: str) -> list[dict]:
    masked = mask_markdown(text)
    blocks = paragraph_blocks(parse_blocks(masked))
    return [
        {
            "number": index,
            "line": block.line,
            "kind": block.kind,
            "text": re.sub(r"\s+", " ", block.text).strip(),
        }
        for index, block in enumerate(blocks, start=1)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="List every paragraph-level item with a number and line.")
    parser.add_argument("file", help="Markdown or plain-text file")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    inventory = build_inventory(read_source_file(args.file))
    if args.json:
        print(json.dumps({"file": args.file, "paragraphs": inventory}, ensure_ascii=False, indent=2))
        return 0

    print(f"{args.file}: {len(inventory)} items")
    for item in inventory:
        print(f"[{item['number']}] L{item['line']} {item['kind']}: {item['text']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
