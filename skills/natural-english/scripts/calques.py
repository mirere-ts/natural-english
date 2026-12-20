#!/usr/bin/env python3
"""calques.py - list metaphor, jargon, and nominalization candidates.

This is the final vocabulary check from SKILL.md section 6. It does not decide
whether a phrase is wrong; it only puts candidates in front of the reader,
including phrases in headings, table cells, and bullet points.

Usage:
    python3 scripts/calques.py <file.md> [--json]
"""

from __future__ import annotations

import argparse
import json
import re

from textcore import mask_markdown, offset_to_line, read_source_file


def _phrase_pattern(phrase: str) -> re.Pattern:
    escaped = re.escape(phrase).replace("\\ ", r"\s+").replace("'", "['’]")
    return re.compile(r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])", re.I)


_METAPHOR_PHRASES = [
    "move the needle",
    "low-hanging fruit",
    "circle back",
    "double-click on",
    "boil the ocean",
    "take a step back",
    "north star",
    "guardrails",
    "table stakes",
    "flywheel",
    "lean in",
    "level up",
    "supercharge",
    "turbocharge",
    "spin up",
    "bake in",
    "land and expand",
    "blue-sky thinking",
    "elephant in the room",
    "tip of the iceberg",
    "double-edged sword",
    "herding cats",
    "singing from the same hymn sheet",
    "drink the kool-aid",
    "move fast and break things",
    "unpack",
    "surface",
    "socialize",
    "operationalize",
    "ideate",
    "synergize",
    "pivot",
    "disrupt",
    "at the end of the day",
    "in the weeds",
    "take offline",
    "close the loop",
    "align on",
    "bandwidth",
    "north-star",
]
_METAPHOR_PATTERNS = [(phrase, _phrase_pattern(phrase)) for phrase in _METAPHOR_PHRASES]

_ANTHROPOMORPHISM_RE = re.compile(
    r"\b(?:system|server|service|app|application|database|code|config(?:uration)?|data|model|"
    r"algorithm|cache|queue|pipeline|job|process|api|platform|tool|software|computer|machine)"
    r"\s+(?:wants?|thinks?|decides?|knows?|remembers?|learns?|likes?|prefers?|hates?|tries?|"
    r"refuses?|asks?|tells?|says?|speaks?|understands?|expects?|believes?|is happy|is confused|"
    r"is aware)\b",
    re.I,
)
_NOMINALIZATION_RE = re.compile(
    r"\b(?:the\s+)?(?:implementation|utilization|creation|improvement|management|processing|"
    r"execution|establishment|realization|reduction|optimization|handling|assessment|evaluation|"
    r"analysis|review|development|delivery|adoption|integration|migration|configuration|"
    r"documentation|onboarding|maintenance|monitoring|resolution|verification|validation)\s+of\b",
    re.I,
)
_WEAK_VERB_RE = re.compile(
    r"\b(?:perform(?:ed|s)?|conduct(?:ed|s)?|provide(?:d|s)?|make(?:s|d)?|give|gives|gave|"
    r"take|takes|took|have|has|had)\s+(?:a|an|the)\s+"
    r"(?:analysis|assessment|review|evaluation|decision|consideration|support|impact|effect|"
    r"improvement|change|update|check|test|comparison|discussion|investigation|examination)\b",
    re.I,
)

_CATEGORY_HINTS = {
    "business metaphor": "The source may have a plain statement of what happens. Say that instead of the figure of speech.",
    "system anthropomorphism": "Say what the system does and what the reader observes, not what it wants or thinks.",
    "nominalization": "Name the actor and the action as a verb: who does what to what.",
    "weak verb + noun": "Use the verb buried in the noun: analyze, decide, review, compare.",
}


def find_candidates(text: str) -> list[dict]:
    masked = mask_markdown(text)
    candidates: list[dict] = []
    occupied: list[tuple[int, int]] = []

    def add(start: int, end: int, match_text: str, category: str) -> None:
        if any(start < other_end and end > other_start for other_start, other_end in occupied):
            return
        occupied.append((start, end))
        line = offset_to_line(masked, start)
        snippet = re.sub(r"\s+", " ", masked[max(0, start - 55):end + 75]).strip()
        candidates.append(
            {
                "line": line,
                "category": category,
                "match": match_text,
                "excerpt": snippet,
                "hint": _CATEGORY_HINTS[category],
                "offset": start,
            }
        )

    for phrase, pattern in sorted(_METAPHOR_PATTERNS, key=lambda item: len(item[0]), reverse=True):
        for match in pattern.finditer(masked):
            add(match.start(), match.end(), match.group(0), "business metaphor")
    for match in _ANTHROPOMORPHISM_RE.finditer(masked):
        add(match.start(), match.end(), match.group(0), "system anthropomorphism")
    for match in _NOMINALIZATION_RE.finditer(masked):
        add(match.start(), match.end(), match.group(0), "nominalization")
    for match in _WEAK_VERB_RE.finditer(masked):
        add(match.start(), match.end(), match.group(0), "weak verb + noun")

    return sorted(candidates, key=lambda item: (item["offset"], item["category"]))


def main() -> int:
    parser = argparse.ArgumentParser(description="List metaphor, jargon, anthropomorphism, and nominalization candidates.")
    parser.add_argument("file", help="Markdown or plain-text file")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    candidates = find_candidates(read_source_file(args.file))
    for item in candidates:
        item.pop("offset", None)
    if args.json:
        print(json.dumps({"file": args.file, "candidates": candidates}, ensure_ascii=False, indent=2))
        return 0

    if not candidates:
        print("No metaphor or nominalization candidates found.")
        return 0
    print(f"{args.file}: {len(candidates)} candidate(s); judge each in context")
    for item in candidates:
        print(f"L{item['line']} [{item['category']}] \"{item['match']}\"")
        print(f"    {item['excerpt']}")
        print(f"    Check: {item['hint']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
