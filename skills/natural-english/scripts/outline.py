#!/usr/bin/env python3
"""outline.py - extract the document skeleton: headings, paragraph leads, bullets.

The output is for the structural review in SKILL.md section 5. The script only
extracts; it does not decide whether the structure is good.

Usage:
    python3 scripts/outline.py <file.md> [--json]
"""

from __future__ import annotations

import argparse
import json
import re

from textcore import first_sentence, mask_markdown, parse_blocks, read_source_file, word_count

_TEMPLATE_HEADING_RE = re.compile(
    r"^(?:introduction|overview|background|conclusion|summary|key takeaways?|takeaways|"
    r"final thoughts?|closing thoughts?|concluding thoughts?|what's next|next steps|"
    r"the bottom line|why it matters|in this article|about this (?:article|guide|post)|"
    r"final words?|wrapping up)\b",
    re.I,
)


def build_outline(text: str) -> tuple[list[dict], dict]:
    masked = mask_markdown(text)
    blocks = parse_blocks(masked)
    entries: list[dict] = []
    index = 0
    while index < len(blocks):
        block = blocks[index]
        if block.kind == "heading":
            entries.append(
                {"line": block.line, "kind": "heading", "level": block.level, "text": block.text}
            )
            index += 1
            continue
        if block.kind == "paragraph":
            entries.append({"line": block.line, "kind": "paragraph", "text": first_sentence(block.text)})
            index += 1
            continue
        if block.kind == "bullet":
            start = block.line
            count = 0
            while index < len(blocks) and blocks[index].kind == "bullet":
                count += 1
                index += 1
            entries.append({"line": start, "kind": "bullets", "count": count, "text": f"({count} bullets)"})
            continue
        index += 1

    headings = [block for block in blocks if block.kind == "heading"]
    heading_lengths = [word_count(block.text) for block in headings]
    stats = {
        "heading_count": len(headings),
        "heading_levels": {
            str(level): sum(1 for block in headings if block.level == level) for level in range(1, 7)
        },
        "heading_words_mean": sum(heading_lengths) / len(heading_lengths) if heading_lengths else 0.0,
        "template_heading_count": sum(1 for block in headings if _TEMPLATE_HEADING_RE.match(block.text.strip())),
        "paragraph_count": sum(1 for block in blocks if block.kind == "paragraph"),
        "bullet_count": sum(1 for block in blocks if block.kind == "bullet"),
        "table_row_count": sum(1 for block in blocks if block.kind == "table"),
    }
    return entries, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract headings, paragraph leads, and bullet groups.")
    parser.add_argument("file", help="Markdown or plain-text file")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    entries, stats = build_outline(read_source_file(args.file))
    if args.json:
        print(json.dumps({"file": args.file, "stats": stats, "outline": entries}, ensure_ascii=False, indent=2))
        return 0

    for entry in entries:
        if entry["kind"] == "heading":
            print(f"L{entry['line']} H{entry['level']}: {entry['text']}")
        elif entry["kind"] == "paragraph":
            print(f"L{entry['line']} lead: {entry['text']}")
        else:
            print(f"L{entry['line']} bullets: {entry['text']}")
    print("\n--- Heading stats ---")
    print(f"headings: {stats['heading_count']}  template-like: {stats['template_heading_count']}")
    print(f"mean heading length: {stats['heading_words_mean']:.1f} words")
    print(f"levels: {stats['heading_levels']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
