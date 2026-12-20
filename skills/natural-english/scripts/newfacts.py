#!/usr/bin/env python3
"""newfacts.py - list numbers, dates, and names that appear only in the revision.

This is a mechanical aid for the rule at the top of SKILL.md: revise without
adding facts. It catches new numbers, dates, and proper nouns. It cannot catch
new details written with ordinary nouns, a shift in certainty, or a changed
speaker, and it ignores sentence-opening single capitalized words because they
are usually ordinary nouns. An empty result is not proof.

Usage:
    python3 scripts/newfacts.py <original.md> <revised.md> [--json]
    python3 scripts/newfacts.py --git <revised.md> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from textcore import mask_markdown, offset_to_line, read_source_file

_NUMBER_RE = re.compile(
    r"(?<![A-Za-z0-9])(?:[$€£¥]\s?)?\d[\d,]*(?:\.\d+)?"
    r"(?:\s?(?:%|percent|per\s+cent|percentage\s+points?|min(?:ute)?s?|hours?|hrs?|days?|weeks?|"
    r"months?|years?|times?|x|people|users?|customers?|teams?|members?|employees?|companies|"
    r"countries|stores?|orders?|requests?|dollars?|usd|eur|gbp|jpy|yen|points?|billion|million|"
    r"thousand|bn|m|k))?(?![A-Za-z0-9])",
    re.I,
)
_DATE_RE = re.compile(
    r"\b(?:\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}/\d{1,2}(?:/\d{2,4})?|"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?\s+"
    r"\d{1,2}(?:,\s*\d{4})?|\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|"
    r"May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|"
    r"Dec(?:ember)?)\s+\d{4})\b",
    re.I,
)
# Capitalized words, acronyms, and product-style names.
_NAME_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z][A-Za-z0-9]*(?:[A-Z][A-Za-z0-9]*)*(?:[-'][A-Za-z0-9]+)*")
_STOPWORDS = {
    "the", "a", "an", "this", "that", "these", "those", "it", "its", "we", "our", "they",
    "their", "you", "your", "i", "he", "she", "his", "her", "there", "here", "when", "where",
    "while", "after", "before", "if", "because", "than", "then", "and", "or", "but", "for",
    "nor", "so", "yet", "in", "on", "at", "to", "of", "with", "by", "as", "from", "into",
    "over", "under", "about", "after", "all", "any", "both", "each", "every", "few", "more",
    "most", "other", "some", "such", "no", "not", "only", "same", "too", "can", "will",
    "just", "should", "now", "is", "are", "was", "were", "be", "been", "has", "have", "had",
    "do", "does", "did", "how", "why", "what", "who", "which", "also", "however", "moreover",
    "furthermore", "additionally", "finally", "first", "second", "third", "next", "last",
    "many", "much", "several", "one", "two", "three", "yes", "here's", "it's", "that's",
    "there's", "we're", "they're", "you're", "i'm", "let's", "don't", "doesn't", "isn't",
}


def _normalize_number(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace(",", "").strip().lower())


def _normalize_name(value: str) -> str:
    return value.lower()


def _is_sentence_start(text: str, start: int) -> bool:
    line_start = text.rfind("\n", 0, start) + 1
    prefix = text[line_start:start]
    cleaned = re.sub(r"^\s*(?:[-*+]|\d+[.)]|#{1,6}|>)\s+", "", prefix)
    cleaned = re.sub(r"^[\s*_\"'(\[]+", "", cleaned)
    if not cleaned.strip():
        return True
    before = prefix.rstrip(" \t*_\"'([")
    return bool(before) and before[-1] in ".!?:;"


def _looks_distinctive(token: str) -> bool:
    """A token whose capitalization marks it as a name even at sentence start."""
    if token.isupper() and len(token) >= 2:
        return True
    if re.search(r"[a-z][A-Z]", token):
        return True
    return any(ch.isdigit() or ch in "-_." for ch in token)


def _followed_by_capitalized(text: str, end: int) -> bool:
    return bool(re.match(r"^\s+[A-Z][A-Za-z0-9]", text[end:]))


def extract_items(text: str) -> list[dict]:
    """Return factual tokens in document order: numbers, dates, and names."""
    items: list[dict] = []
    occupied: list[tuple[int, int]] = []

    def overlaps(start: int, end: int) -> bool:
        return any(start < other_end and end > other_start for other_start, other_end in occupied)

    for match in _DATE_RE.finditer(text):
        occupied.append(match.span())
        items.append(
            {
                "kind": "date",
                "value": _normalize_number(match.group(0)),
                "display": match.group(0),
                "offset": match.start(),
            }
        )
    for match in _NUMBER_RE.finditer(text):
        if overlaps(match.start(), match.end()):
            continue
        occupied.append(match.span())
        items.append(
            {
                "kind": "number",
                "value": _normalize_number(match.group(0)),
                "display": match.group(0),
                "offset": match.start(),
            }
        )
    for match in _NAME_RE.finditer(text):
        token = match.group(0)
        if token.lower() in _STOPWORDS:
            continue
        if len(token) == 1 and token.isalpha():
            continue
        # A sentence-opening capitalized common noun ("Engineers") is not a
        # proper name. Keep it only if its shape marks a name or it starts a
        # multi-word proper phrase. shortcut: a single-word name that appears
        # only at sentence start can be missed; the by-eye check covers it.
        if _is_sentence_start(text, match.start()):
            if not (_looks_distinctive(token) or _followed_by_capitalized(text, match.end())):
                continue
        items.append(
            {
                "kind": "name",
                "value": _normalize_name(token),
                "display": token,
                "offset": match.start(),
            }
        )
    return sorted(items, key=lambda item: item["offset"])


def find_new_items(original: str, revised: str) -> list[dict]:
    original_keys = {(item["kind"], item["value"]) for item in extract_items(original)}
    # Code in the original counts as already present; code in the revision is not prose.
    revised_analysis = mask_markdown(revised)
    seen: set[tuple[str, str]] = set()
    new_items: list[dict] = []
    for item in extract_items(revised_analysis):
        key = (item["kind"], item["value"])
        if key in original_keys or key in seen:
            continue
        seen.add(key)
        new_items.append(
            {
                "line": offset_to_line(revised_analysis, item["offset"]),
                "kind": item["kind"],
                "value": item["display"],
            }
        )
    return sorted(new_items, key=lambda item: (item["line"], item["kind"], item["value"].lower()))


def read_git_head(path: str) -> str:
    target = Path(path).resolve()
    try:
        root = subprocess.check_output(
            ["git", "-C", str(target.parent), "rev-parse", "--show-toplevel"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        relative = target.relative_to(Path(root).resolve()).as_posix()
        return subprocess.check_output(
            ["git", "-C", root, "show", f"HEAD:{relative}"],
            text=True,
            stderr=subprocess.PIPE,
        )
    except (subprocess.CalledProcessError, ValueError, OSError) as exc:
        detail = ""
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            detail = f": {str(exc.stderr).strip().splitlines()[-1]}"
        print(f"error: cannot read the previous version from git{detail}", file=sys.stderr)
        raise SystemExit(1)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="List numbers, dates, and proper names that occur only in the revised document."
    )
    parser.add_argument("files", nargs="+", help="<original> <revised>, or <revised> with --git")
    parser.add_argument("--git", action="store_true", help="Use the last committed version as the original")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    if args.git:
        if len(args.files) != 1:
            parser.error("--git takes exactly one file (the revised document)")
        revised_path = args.files[0]
        revised = read_source_file(revised_path)
        original = read_git_head(revised_path)
    else:
        if len(args.files) != 2:
            parser.error("give <original> <revised>, or use --git <revised>")
        original_path, revised_path = args.files
        original = read_source_file(original_path)
        revised = read_source_file(revised_path)

    new_items = find_new_items(original, revised)
    if args.json:
        print(json.dumps({"revised": revised_path, "new_items": new_items}, ensure_ascii=False, indent=2))
        return 0

    if not new_items:
        print("No new numbers, dates, or proper names found.")
        print("This does not prove that no facts were added. Check certainty and ordinary nouns by eye.")
        return 0
    print(f"{revised_path}: {len(new_items)} item(s) not found in the original")
    for item in new_items:
        print(f"L{item['line']} [{item['kind']}] {item['value']}")
    print("\nCheck each item against the original. If it is not directly supported, delete it or restore the original.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
