#!/usr/bin/env python3
"""Shared helpers for the natural-english check scripts.

Nothing here judges prose. This module only reads Markdown, masks code and
links, splits sentences, and builds the line-numbered block list that the
lint, outline, paragraphs, terms, calques, and newfacts scripts share.
"""

from __future__ import annotations

import dataclasses
import re
import statistics
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Shared result type
# ---------------------------------------------------------------------------


@dataclasses.dataclass
class Finding:
    line: int
    category: str
    excerpt: str
    severity: str  # "info" | "warn" | "critical"
    detail: str = ""
    related_lines: list[int] | None = None
    status: str | None = None
    hint: str = ""

    def __post_init__(self) -> None:
        if self.related_lines is not None:
            self.related_lines = sorted(set(self.related_lines))

    def to_dict(self) -> dict:
        data = dataclasses.asdict(self)
        if data.get("status") is None:
            data.pop("status", None)
        if not data.get("hint"):
            data.pop("hint", None)
        return data


# ---------------------------------------------------------------------------
# Markdown structure
# ---------------------------------------------------------------------------

_FRONT_MATTER_LINE_RE = re.compile(r"^---\s*$")
_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
_LIST_ITEM_RE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])[ \t]+(.*)$")
_TABLE_DELIMITER_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)+\|?\s*$")
_HORIZONTAL_RULE_RE = re.compile(r"^\s*(?:[-*_]\s*){3,}$")
_BLOCKQUOTE_RE = re.compile(r"^\s*>\s?(.*)$")
_INLINE_CODE_RE = re.compile(r"(`+)([^\n]*?)\1")
_LINK_TARGET_RE = re.compile(r"(\[[^\]\n]*\])(\([^)\n]*\))")
_IMAGE_TARGET_RE = re.compile(r"(!\[[^\]\n]*\])(\([^)\n]*\))")
_AUTOLINK_RE = re.compile(r"<(?:https?://[^>\n]+|mailto:[^>\n]+)>")
_BARE_URL_RE = re.compile(r"https?://[^\s<>()]+")
_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
_HTML_TAG_RE = re.compile(r"</?[A-Za-z][^>\n]*>")


def _blank_keep_newlines(segment: str) -> str:
    return "".join("\n" if ch == "\n" else "\r" if ch == "\r" else " " for ch in segment)


def _mask_code_and_frontmatter(text: str) -> str:
    """Blank fenced code blocks and YAML front matter, keeping offsets intact."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    in_front_matter = False

    for index, line in enumerate(lines):
        stripped = line.strip()
        if index == 0 and _FRONT_MATTER_LINE_RE.match(line.rstrip("\r\n")):
            in_front_matter = True
            out.append(_blank_keep_newlines(line))
            continue
        if in_front_matter:
            out.append(_blank_keep_newlines(line))
            if _FRONT_MATTER_LINE_RE.match(line.rstrip("\r\n")):
                in_front_matter = False
            continue

        fence = _FENCE_OPEN_RE.match(line)
        if not in_fence and fence:
            in_fence = True
            fence_char = fence.group(1)[0]
            fence_len = len(fence.group(1))
            out.append(_blank_keep_newlines(line))
            continue
        if in_fence:
            out.append(_blank_keep_newlines(line))
            body = stripped.rstrip("\r\n")
            if (
                body.startswith(fence_char * fence_len)
                and set(body.strip()) <= {fence_char}
            ):
                in_fence = False
            continue
        out.append(line)

    return "".join(out)


def _mask_regex(text: str, pattern: re.Pattern, group: int = 0) -> str:
    chars = list(text)
    for match in pattern.finditer(text):
        start, end = match.span(group)
        for index in range(start, end):
            if chars[index] not in "\r\n":
                chars[index] = " "
    return "".join(chars)


def mask_markdown(text: str) -> str:
    """Return text with code, front matter, HTML, and link targets blanked.

    Character offsets and line numbers stay identical to the input, so a
    detector can search the masked text and report the original line.
    """
    masked = _mask_code_and_frontmatter(text)
    masked = _mask_regex(masked, _HTML_COMMENT_RE)
    masked = _mask_regex(masked, _INLINE_CODE_RE)
    masked = _mask_regex(masked, _IMAGE_TARGET_RE, group=2)
    masked = _mask_regex(masked, _LINK_TARGET_RE, group=2)
    masked = _mask_regex(masked, _AUTOLINK_RE)
    masked = _mask_regex(masked, _BARE_URL_RE)
    masked = _mask_regex(masked, _HTML_TAG_RE)
    return masked


def strip_fenced_code(text: str) -> str:
    """Blank fenced code blocks only. Used by newfacts on the revised draft."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for line in lines:
        fence = _FENCE_OPEN_RE.match(line)
        if not in_fence and fence:
            in_fence = True
            fence_char = fence.group(1)[0]
            fence_len = len(fence.group(1))
            out.append(_blank_keep_newlines(line))
            continue
        if in_fence:
            out.append(_blank_keep_newlines(line))
            body = line.strip().rstrip("\r\n")
            if body.startswith(fence_char * fence_len) and set(body.strip()) <= {fence_char}:
                in_fence = False
            continue
        out.append(line)
    return "".join(out)


def offset_to_line(text: str, offset: int) -> int:
    return text.count("\n", 0, max(0, offset)) + 1


# ---------------------------------------------------------------------------
# Block parsing
# ---------------------------------------------------------------------------


@dataclasses.dataclass
class Block:
    kind: str  # "heading" | "paragraph" | "bullet" | "table"
    line: int
    text: str
    level: int = 0
    line_map: list[int] = dataclasses.field(default_factory=list)

    def line_at(self, offset: int) -> int:
        if not self.line_map:
            return self.line
        index = min(max(offset, 0), len(self.line_map) - 1)
        return self.line_map[index]


def _join_prose(lines: list[tuple[int, str]]) -> Block:
    parts: list[str] = []
    line_map: list[int] = []
    for line_number, text in lines:
        text = text.strip()
        if not text:
            continue
        if parts:
            parts.append(" ")
            line_map.append(line_number)
        parts.append(text)
        line_map.extend([line_number] * len(text))
    return Block("paragraph", lines[0][0], "".join(parts), line_map=line_map)


def parse_blocks(masked_text: str) -> list[Block]:
    """Parse masked Markdown into headings, paragraphs, bullets, and table rows."""
    lines = masked_text.split("\n")
    blocks: list[Block] = []
    prose: list[tuple[int, str]] = []

    def flush_prose() -> None:
        nonlocal prose
        if prose:
            blocks.append(_join_prose(prose))
            prose = []

    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            flush_prose()
            continue

        heading = _HEADING_RE.match(line)
        if heading:
            flush_prose()
            text = heading.group(2).strip()
            blocks.append(
                Block("heading", line_number, text, level=len(heading.group(1)), line_map=[line_number] * len(text))
            )
            continue

        item = _LIST_ITEM_RE.match(line)
        if item:
            flush_prose()
            text = item.group(2).strip()
            blocks.append(Block("bullet", line_number, text, line_map=[line_number] * len(text)))
            continue

        if _TABLE_DELIMITER_RE.match(line):
            flush_prose()
            continue

        if line.count("|") >= 2 and not heading:
            flush_prose()
            text = line.strip()
            blocks.append(Block("table", line_number, text, line_map=[line_number] * len(text)))
            continue

        if _HORIZONTAL_RULE_RE.match(line):
            flush_prose()
            continue

        quote = _BLOCKQUOTE_RE.match(line)
        if quote:
            text = quote.group(1).strip()
            if text:
                prose.append((line_number, text))
            else:
                flush_prose()
            continue

        prose.append((line_number, line))

    flush_prose()
    return blocks


def paragraph_blocks(blocks: list[Block]) -> list[Block]:
    """Blocks that count as paragraphs for the paragraph-by-paragraph review."""
    return [block for block in blocks if block.kind in {"heading", "paragraph", "bullet", "table"}]


# ---------------------------------------------------------------------------
# Sentence and word utilities
# ---------------------------------------------------------------------------


_ALWAYS_ABBREVIATIONS = {"e.g", "i.e", "a.m", "p.m"}
_TITLE_ABBREVIATIONS = {
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "rev", "gen", "col", "capt", "lt", "sgt",
    "fig", "eq", "ref", "ch", "sec", "vol", "pp", "p",
}
_GENERAL_ABBREVIATIONS = {
    "etc", "vs", "inc", "ltd", "co", "corp", "dept", "est", "approx", "no", "nos", "al", "ca",
    "cf", "ed", "eds", "jan", "feb", "mar", "apr", "jun", "jul", "aug", "sep", "sept", "oct",
    "nov", "dec",
}
_SENTENCE_BOUNDARY_RE = re.compile(r"[.!?]+[\"')\]*_]*(?=\s|$)")
_LAST_TOKEN_RE = re.compile(r"([A-Za-z][A-Za-z.]*)$")
_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?(?:-[A-Za-z0-9]+)*")


def split_sentences_with_offsets(text: str) -> list[tuple[str, int]]:
    """Split prose into sentences and return each sentence with its offset."""
    sentences: list[tuple[str, int]] = []
    start = 0
    length = len(text)

    def emit(end: int) -> None:
        nonlocal start
        raw = text[start:end]
        stripped = raw.strip()
        if stripped:
            leading = len(raw) - len(raw.lstrip())
            sentences.append((stripped, start + leading))
        start = end

    for match in _SENTENCE_BOUNDARY_RE.finditer(text):
        boundary = match.start()
        rest = text[match.end():].lstrip()

        if text[boundary] == ".":
            if (
                boundary > 0
                and text[boundary - 1].isdigit()
                and match.end() < length
                and text[match.end()].isdigit()
            ):
                continue
            before = text[start:boundary]
            token_match = _LAST_TOKEN_RE.search(before)
            if token_match:
                token = token_match.group(1)
                lowered = token.lower().rstrip(".")
                is_dotted_acronym = bool(re.fullmatch(r"(?:[a-z]\.){2,}[a-z]?", lowered + "."))
                is_initial = bool(re.fullmatch(r"[A-Z]", token))
                if is_initial:
                    continue
                if lowered in _ALWAYS_ABBREVIATIONS:
                    continue
                if is_dotted_acronym:
                    if rest and rest[0].isupper():
                        pass
                    else:
                        continue
                elif lowered in _TITLE_ABBREVIATIONS:
                    continue
                elif lowered in _GENERAL_ABBREVIATIONS and rest and rest[0].islower():
                    continue
        emit(match.end())

    if start < length:
        emit(length)
    return sentences


def split_sentences(text: str) -> list[str]:
    return [sentence for sentence, _ in split_sentences_with_offsets(text)]


def first_sentence(text: str) -> str:
    sentences = split_sentences(text)
    return sentences[0] if sentences else text.strip()


def word_tokens(text: str) -> list[str]:
    return _WORD_RE.findall(text)


def word_count(text: str) -> int:
    return len(word_tokens(text))


def coefficient_of_variation(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = statistics.fmean(values)
    if mean == 0:
        return 0.0
    return statistics.pstdev(values) / mean


def coefficient_of_variation_paragraph_counts(counts: list[int]) -> float:
    return coefficient_of_variation([float(value) for value in counts])


def make_excerpt(line_text: str, match_text: str = "", width: int = 88) -> str:
    """Return a short excerpt from one source line, centered on the match if possible."""
    collapsed = re.sub(r"\s+", " ", line_text).strip()
    if len(collapsed) <= width:
        return collapsed
    if match_text:
        index = collapsed.lower().find(match_text.lower().strip())
        if index >= 0:
            center = index + len(match_text) // 2
            start = max(0, min(len(collapsed) - width, center - width // 2))
            end = min(len(collapsed), start + width)
            prefix = "..." if start > 0 else ""
            suffix = "..." if end < len(collapsed) else ""
            return prefix + collapsed[start:end].strip() + suffix
    return collapsed[: width - 3].rstrip() + "..."


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------


def read_source_file(path: str) -> str:
    """Read a UTF-8 document, or exit with a short message on input errors."""
    target = Path(path)
    if not target.exists():
        print(f"error: file not found: {path}", file=sys.stderr)
        raise SystemExit(1)
    if target.is_dir():
        print(f"error: not a file: {path}", file=sys.stderr)
        raise SystemExit(1)
    try:
        return target.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: {path} is not valid UTF-8 ({exc})", file=sys.stderr)
        raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        raise SystemExit(1)
