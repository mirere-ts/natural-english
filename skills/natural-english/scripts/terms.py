#!/usr/bin/env python3
"""terms.py - list acronyms, product-style names, and capitalized terms on first use.

Whether a candidate is a term the reader needs explained is a judgment for the
agent. The "gloss?" column is only a hint: it looks nearby for a parenthetical
expansion, "stands for", "is a", or a similar appositive.

Usage:
    python3 scripts/terms.py <file.md> [--json]
"""

from __future__ import annotations

import argparse
import json
import re

from textcore import mask_markdown, offset_to_line, read_source_file

_ACRONYM_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z]{2,6}[0-9]*s?(?![A-Za-z0-9])")
_CAMEL_RE = re.compile(r"(?<![A-Za-z0-9])(?:[a-z]+[A-Z][A-Za-z0-9]*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*)(?![A-Za-z0-9])")
_PROPER_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z][a-zA-Z0-9]+(?![A-Za-z0-9])")
_GLOSS_BEFORE_RE = re.compile(r"\(\s*$")
_GLOSS_AFTER_RE = re.compile(
    r"^\s*(?:\([^)]{3,}\)|(?:,\s*)?(?:or|meaning|which means|that is|i\.e\.)\b|"
    r"(?:is|are)\s+(?:a|an|the)\s+|(?:stands for|is short for|refers to)\b)",
    re.I,
)

_ALL_CAPS_WORDS = {
    "THE", "AND", "FOR", "NOT", "BUT", "YOU", "ARE", "WAS", "ALL", "NEW", "HOW", "WHY", "WHO",
    "WHAT", "WHEN", "WHERE", "WITH", "FROM", "THIS", "THAT", "THESE", "THOSE", "OVER", "UNDER",
    "INTO", "ONTO", "YOUR", "OUR", "ITS", "HAS", "HAVE", "CAN", "WILL", "MAY", "ONE", "TWO",
    "OUT", "OFF", "PER", "VIA", "YES", "NOW", "GET", "USE", "SEE", "TRY", "LET", "PUT", "SAY",
}
_UNIT_WORDS = {
    "a", "an", "the", "of", "to", "in", "on", "for", "and", "or", "but", "with", "by", "as",
    "at", "from", "is", "are", "was", "were", "be", "been", "this", "that", "these", "those",
    "it", "its", "we", "our", "they", "their", "you", "your", "i", "he", "she", "his", "her",
    "there", "here", "when", "where", "while", "after", "before", "if", "because", "than",
}


def _is_mid_sentence(text: str, start: int) -> bool:
    line_start = text.rfind("\n", 0, start) + 1
    line_prefix = text[line_start:start]
    cleaned = re.sub(r"^\s*(?:[-*+]|\d+[.)]|#{1,6}|>)\s+", "", line_prefix)
    cleaned = re.sub(r"^[\s*_\"'(\[]+", "", cleaned)
    if not cleaned.strip():
        return False
    before = line_prefix.rstrip(" \t*_\"'([")
    return bool(before) and before[-1] not in ".!?:;"


def _has_gloss_hint(text: str, start: int, end: int) -> bool:
    before = text[max(0, start - 120):start]
    after = text[end:end + 140]
    return bool(_GLOSS_BEFORE_RE.search(before) or _GLOSS_AFTER_RE.search(after))


def find_terms(text: str) -> list[dict]:
    masked = mask_markdown(text)
    # Heading labels are not terminology candidates; blank the lines, keep offsets.
    masked = re.sub(
        r"^( {0,3}#{1,6}[ \t]+.*)$",
        lambda match: " " * len(match.group(1)),
        masked,
        flags=re.M,
    )
    candidates: dict[str, dict] = {}
    seen_spans: set[tuple[int, int]] = set()

    def record_if_new(token: str, start: int, end: int) -> None:
        if (start, end) in seen_spans:
            return
        seen_spans.add((start, end))
        _record(candidates, masked, token, start, end)

    for match in _ACRONYM_RE.finditer(masked):
        token = match.group(0)
        if token.upper() in _ALL_CAPS_WORDS or token.isdigit():
            continue
        record_if_new(token, match.start(), match.end())
    for match in _CAMEL_RE.finditer(masked):
        record_if_new(match.group(0), match.start(), match.end())
    for match in _PROPER_RE.finditer(masked):
        token = match.group(0)
        if token.upper() in _ALL_CAPS_WORDS:
            continue
        if not _is_mid_sentence(masked, match.start()):
            continue
        if token.lower() in _UNIT_WORDS:
            continue
        record_if_new(token, match.start(), match.end())
    return sorted(candidates.values(), key=lambda item: (item["first_offset"], item["term"].lower()))


def _record(candidates: dict[str, dict], text: str, token: str, start: int, end: int) -> None:
    key = token.lower()
    if key not in candidates:
        candidates[key] = {
            "term": token,
            "first_offset": start,
            "first_line": offset_to_line(text, start),
            "count": 0,
            "has_gloss_hint": False,
            "context": "",
        }
    item = candidates[key]
    item["count"] += 1
    if not item["has_gloss_hint"] and _has_gloss_hint(text, start, end):
        item["has_gloss_hint"] = True
    if not item["context"]:
        snippet = text[max(0, start - 60):end + 80]
        item["context"] = re.sub(r"\s+", " ", snippet).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="List acronyms and capitalized terms in order of first use.")
    parser.add_argument("file", help="Markdown or plain-text file")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    terms = find_terms(read_source_file(args.file))
    for item in terms:
        item.pop("first_offset", None)
    if args.json:
        print(json.dumps({"file": args.file, "terms": terms}, ensure_ascii=False, indent=2))
        return 0

    if not terms:
        print("No acronyms or capitalized terms found.")
        return 0
    print(f"{args.file}: {len(terms)} term candidate(s)")
    for item in terms:
        gloss = "yes" if item["has_gloss_hint"] else "no"
        print(
            f"L{item['first_line']} {item['term']}  (count={item['count']}, gloss hint={gloss})\n"
            f"    {item['context']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
