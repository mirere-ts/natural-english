#!/usr/bin/env python3
"""lint.py - deterministic checks for English prose that often reads as AI-written.

The linter reports suspicions, not verdicts. Every finding names the pattern it
saw and gives a short repair hint; the agent decides in context whether to fix
it or keep it. There are no third-party dependencies.

Usage:
    python3 scripts/lint.py <file.md> [--json] [--genre tech|business|essay]
    python3 scripts/lint.py <file.md> --baseline previous.json
    python3 scripts/lint.py <file.md> --experimental
    python3 scripts/lint.py <file.md> --reading-load
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from textcore import (
    Finding,
    Block,
    coefficient_of_variation,
    make_excerpt,
    mask_markdown,
    offset_to_line,
    parse_blocks,
    paragraph_blocks,
    read_source_file,
    split_sentences_with_offsets,
    word_count,
)

# ---------------------------------------------------------------------------
# Phrase tables
# ---------------------------------------------------------------------------

_GROUP_META = {
    "cliche": {
        "severity": "critical",
        "description": "stock opening or closing line",
        "hint": (
            "Delete it or state the concrete point directly. If it is part of a quotation, "
            "title, or product name, keep it."
        ),
    },
    "meta": {
        "severity": "critical",
        "description": "stock opening or closing line",
        "hint": (
            "Delete commentary about the document and state the point itself. "
            "Keep the phrase only in a quotation, title, or product name."
        ),
    },
    "buzzword": {
        "severity": "warn",
        "description": "overused business or tech vocabulary",
        "hint": (
            "Use the plain word, or say what actually happens. Do not swap in another "
            "equally broad word. Keep established terms when the audience uses them precisely."
        ),
    },
    "hedge": {
        "severity": "warn",
        "description": "stock hedge or throat-clearing phrase",
        "hint": (
            "State the real certainty: assert what is known, name inferences as inferences, "
            "and label unknowns [VERIFY]. Do not trade one hedge for another."
        ),
    },
    "filler": {
        "severity": "info",
        "description": "filler or intensifier",
        "hint": (
            "Most of these can be deleted without changing meaning. Keep one only when the "
            "sentence needs it or the source supports a concrete replacement."
        ),
    },
    "wordy": {
        "severity": "info",
        "description": "wordy stock phrase",
        "hint": (
            "Use the direct verb or shorter phrase. Do not change certainty, conditions, or "
            "the actor in the sentence."
        ),
    },
}

_PHRASES: list[tuple[str, str, list[str]]] = [
    (
        "cliche",
        "cliche",
        [
            "in today's fast-paced world",
            "in today's world",
            "in the modern world",
            "in the digital age",
            "in the ever-evolving landscape",
            "in the ever-changing landscape",
            "in the fast-paced world of",
            "since the dawn of time",
            "at the end of the day",
            "it goes without saying",
            "needless to say",
            "game-changer",
            "game changer",
            "a testament to",
            "a testament of",
            "serves as a testament",
            "stands as a testament",
            "tip of the iceberg",
            "double-edged sword",
            "have you ever wondered",
            "imagine a world where",
            "picture this",
            "what if i told you",
            "let that sink in",
            "make no mistake",
            "the bottom line is",
            "the real question is",
            "here's the thing",
            "here is the thing",
            "that's the power of",
            "the secret lies in",
            "the key lies in",
        ],
    ),
    (
        "meta",
        "meta",
        [
            "in conclusion",
            "in summary",
            "to sum up",
            "to summarize",
            "all in all",
            "let's dive in",
            "let's dive into",
            "let's delve into",
            "without further ado",
            "buckle up",
            "in this article",
            "in this blog post",
            "in this post",
            "in this section, we",
            "in this section, i",
            "in this guide, we",
            "this article will",
            "this guide will",
            "this post will",
            "we will explore",
            "we'll explore",
            "let's explore",
            "let's take a look",
            "we'll walk through",
            "we will walk through",
            "by the end of this article",
            "by the end of this guide",
            "by the end of this post",
            "in the following section",
            "as we'll see",
            "as we will see",
            "as mentioned earlier",
            "as previously mentioned",
            "as mentioned above",
            "as mentioned before",
            "to wrap up",
            "let's recap",
            "something to keep in mind",
            "here's what you'll learn",
            "here is what you'll learn",
        ],
    ),
    (
        "buzzword",
        "buzzword",
        [
            "ever-evolving",
            "ever-changing",
            "fast-paced",
            "cutting-edge",
            "cutting edge",
            "state-of-the-art",
            "best-in-class",
            "world-class",
            "next-level",
            "thought leader",
            "thought leadership",
            "low-hanging fruit",
            "move the needle",
            "circle back",
            "deep dive",
            "delve into",
            "unpack",
            "navigate the",
            "tapestry",
            "realm",
            "landscape",
            "journey",
            "testament",
            "shed light on",
            "pave the way",
            "paradigm shift",
            "disruptive",
            "transformative",
            "revolutionize",
            "revolutionise",
            "revolutionary",
            "game-changing",
            "groundbreaking",
            "unparalleled",
            "unwavering",
            "seamless",
            "seamlessly",
            "effortless",
            "effortlessly",
            "robust",
            "leverage",
            "harness",
            "unlock",
            "elevate",
            "empower",
            "foster",
            "underscore",
            "bolster",
            "embark",
            "holistic",
            "synergy",
            "synergize",
            "innovative",
            "myriad",
            "plethora",
            "multifaceted",
            "nuanced",
            "intricate",
            "intricacies",
            "vibrant",
            "pivotal",
            "meticulous",
            "meticulously",
            "crucial",
            "paramount",
            "indispensable",
            "cornerstone",
            "beacon",
            "catalyst",
            "north star",
            "guardrails",
            "table stakes",
            "flywheel",
            "ecosystem",
            "value-add",
            "double-click on",
            "take a step back",
            "at its core",
            "in essence",
            "fundamentally",
        ],
    ),
    (
        "hedge",
        "hedge",
        [
            "it can be argued",
            "it could be argued",
            "one could argue",
            "arguably",
            "it is often said",
            "many would agree",
            "it is generally believed",
            "it is widely believed",
            "it is important to note",
            "it's important to note",
            "it is worth noting",
            "it's worth noting",
            "it is crucial to",
            "it's crucial to",
            "it is essential to",
            "it's essential to",
            "cannot be overstated",
            "can't be overstated",
            "in some cases",
            "to some extent",
            "generally speaking",
            "as a general rule",
            "may potentially",
            "could possibly",
            "might possibly",
            "it seems that",
            "it appears that",
            "there is a chance that",
            "it is possible that",
        ],
    ),
    (
        "filler",
        "filler",
        [
            "very",
            "really",
            "quite",
            "extremely",
            "incredibly",
            "remarkably",
            "notably",
            "importantly",
            "indeed",
            "of course",
            "clearly",
            "obviously",
            "simply put",
            "basically",
            "essentially",
            "actually",
            "literally",
            "truly",
            "ultimately",
            "overall",
            "in fact",
            "as a matter of fact",
            "for all intents and purposes",
            "by and large",
            "more often than not",
            "it is worth mentioning",
            "it should be noted that",
            "it is interesting to note that",
            "it is no secret that",
            "there is no doubt that",
            "without a doubt",
        ],
    ),
    (
        "wordy",
        "wordy",
        [
            "in order to",
            "due to the fact that",
            "at this point in time",
            "at the present time",
            "in the event that",
            "in the near future",
            "has the ability to",
            "have the ability to",
            "is able to",
            "are able to",
            "make a decision",
            "take into consideration",
            "take into account",
            "provide support to",
            "conduct an analysis of",
            "perform an analysis of",
            "give consideration to",
            "come to the conclusion that",
            "for the purpose of",
            "with the exception of",
            "a large number of",
            "a small number of",
            "the majority of",
            "in the process of",
            "on a regular basis",
            "in a timely manner",
            "in the field of",
            "in terms of",
            "when it comes to",
            "in relation to",
            "with regard to",
            "with respect to",
            "prior to",
            "subsequent to",
            "in the absence of",
            "in the case of",
            "the fact that",
        ],
    ),
]


def _phrase_pattern(phrase: str) -> re.Pattern:
    escaped = re.escape(phrase)
    escaped = escaped.replace("\\ ", r"\s+").replace("'", "['’]")
    return re.compile(r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])", re.I)


def _build_phrase_patterns() -> list[tuple[str, str, re.Pattern]]:
    seen: set[str] = set()
    pattern_by_phrase: list[tuple[str, str, re.Pattern]] = []
    for group, _label, phrases in _PHRASES:
        for phrase in phrases:
            key = phrase.lower()
            if key in seen:
                continue
            seen.add(key)
            pattern_by_phrase.append((group, phrase, _phrase_pattern(phrase)))
    # Longest first so "in this article, we" wins over the shorter "in this article".
    pattern_by_phrase.sort(key=lambda item: len(item[1]), reverse=True)
    return pattern_by_phrase


_PHRASE_PATTERNS = _build_phrase_patterns()

# ---------------------------------------------------------------------------
# Other detectors
# ---------------------------------------------------------------------------

_ANTITHESIS_PATTERNS = [
    re.compile(r"\bnot\s+(?:just|only|merely|simply)\s+[^.!?;]{1,100}?\s+but\s+(?:also\s+)?", re.I),
    re.compile(r"\bnot\s+because\s+[^.!?;]{1,100}?\s+but\s+because\b", re.I),
    re.compile(
        r"\b(?:it's|it is|this is|that's|that is|they're|they are|we're|we are)\s+not\s+"
        r"(?:(?:just|only|merely|simply|about|a matter of)\s+)?[^.!?;]{1,100}?"
        r"(?:,\s*|\s+[—–-]\s+|\s+)(?:it's|it is|that's|that is|they're|they are|but|rather)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:isn't|aren't|wasn't|weren't)\s+(?:(?:just|only|merely|simply|about|a matter of)\s+)?"
        r"[^.!?;]{1,100}?(?:,\s*|\s+[—–-]\s+|\s+)(?:it's|it is|they're|they are|but|rather)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:is|are|was|were|has|have|had|does|do|did|will|would|can|could|should)\s+not\s+"
        r"[^.!?;]{1,80}?,\s*(?:but|it's|it is|rather)\b",
        re.I,
    ),
]

_TRANSITION_RE = re.compile(
    r"^(However|Moreover|Furthermore|Additionally|In addition|That said|Nevertheless|"
    r"Nonetheless|Consequently|Therefore|Thus|Meanwhile|Similarly|Conversely|Subsequently|Also),?\b",
    re.I,
)

_TEMPLATE_HEADING_RE = re.compile(
    r"^(?:introduction|overview|background|conclusion|summary|key takeaways?|takeaways|"
    r"final thoughts?|closing thoughts?|concluding thoughts?|what's next|next steps|"
    r"the bottom line|why it matters|in this article|about this (?:article|guide|post)|"
    r"final words?|wrapping up)\b",
    re.I,
)

_BOLD_RE = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*|__(?=\S)(.+?)(?<=\S)__")
_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\U0001F1E6-\U0001F1FF]"
)
_EM_DASH_RE = re.compile(r"—|(?<!\d)–(?!\d)")
_DOUBLE_NEGATION_RE = re.compile(
    r"\b(?:not\s+(?:uncommon|unusual|impossible|unlikely|insignificant|unnecessary|unreasonable|"
    r"without|inconsiderable)|cannot\s+fail\s+to|can't\s+fail\s+to|not\s+infrequently)\b",
    re.I,
)
_PARENTHETICAL_RE = re.compile(r"\(([^()]{1,240})\)")
_ABSTRACT_RE = re.compile(
    r"\b(?:important|significant|various|many|key|essential|crucial|fundamental|broad|"
    r"wide range|society|organi[sz]ation|people|world|future|challenge|opportunit\w*|impact|"
    r"value|quality|growth|success|strategy|approach|solution|innovation|transformation|"
    r"landscape|possibility|potential|aspect|factor|element|concept|principle|process|"
    r"system|framework|stakeholder\w*|culture|mindset|perspective|narrative|paradigm)\w*\b",
    re.I,
)
_CAPITALIZED_RE = re.compile(r"\b[A-Z][A-Za-z0-9-]*\b")
_LEAD_RE = re.compile(r"[A-Za-z0-9']+")

_STOPWORDS = {
    "the", "a", "an", "this", "that", "these", "those", "it", "its", "we", "our", "they",
    "their", "i", "you", "your", "he", "she", "his", "her", "there", "here", "in", "on",
    "at", "for", "to", "of", "with", "by", "as", "but", "and", "or", "so", "if", "when",
    "while", "after", "before", "is", "are", "was", "were", "be", "been", "has", "have",
    "had", "do", "does", "did", "will", "would", "can", "could", "should", "may", "might",
    "must", "not", "no", "than", "then", "from", "into", "over", "under", "about", "more",
    "most", "some", "any", "each", "every", "all", "both", "one", "two", "first", "new",
}

EXPERIMENTAL_CATEGORIES = {"low_specificity", "repeated_sentence_lead"}

GENRE_PROFILES: dict[str | None, dict[str, float]] = {
    None: {"long_sentence": 35, "burstiness_cv": 0.22, "bold_per_1000": 3.5, "em_dash_per_1000": 5.0, "transition_ratio": 0.08},
    "tech": {"long_sentence": 30, "burstiness_cv": 0.25, "bold_per_1000": 3.0, "em_dash_per_1000": 4.0, "transition_ratio": 0.06},
    "business": {"long_sentence": 32, "burstiness_cv": 0.23, "bold_per_1000": 2.5, "em_dash_per_1000": 4.0, "transition_ratio": 0.07},
    "essay": {"long_sentence": 40, "burstiness_cv": 0.18, "bold_per_1000": 6.0, "em_dash_per_1000": 12.0, "transition_ratio": 0.12},
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _sentence_list(blocks: list[Block]) -> list[tuple[str, int]]:
    sentences: list[tuple[str, int]] = []
    for block in blocks:
        if block.kind not in {"paragraph", "bullet"}:
            continue
        for sentence, offset in split_sentences_with_offsets(block.text):
            sentences.append((sentence, block.line_at(offset)))
    return sentences


def _excerpt_for(raw_lines: list[str], line: int, match_text: str = "") -> str:
    if 1 <= line <= len(raw_lines):
        return make_excerpt(raw_lines[line - 1], match_text)
    return ""


def _overlaps(span: tuple[int, int], occupied: list[tuple[int, int]]) -> bool:
    start, end = span
    return any(start < other_end and end > other_start for other_start, other_end in occupied)


def _is_mid_sentence(text: str, start: int) -> bool:
    prefix = text[:start].rstrip()
    if not prefix:
        return False
    return prefix[-1] not in ".!?:;\n\"'(["


# ---------------------------------------------------------------------------
# Detectors
# ---------------------------------------------------------------------------


def detect_forbidden_phrases(blocks: list[Block], raw_lines: list[str]) -> list[Finding]:
    findings: list[Finding] = []
    for block in blocks:
        if block.kind not in {"paragraph", "bullet", "heading", "table"}:
            continue
        occupied: list[tuple[int, int]] = []
        for group, label, pattern in _PHRASE_PATTERNS:
            for match in pattern.finditer(block.text):
                if _overlaps(match.span(), occupied):
                    continue
                occupied.append(match.span())
                meta = _GROUP_META[group]
                line = block.line_at(match.start())
                findings.append(
                    Finding(
                        line=line,
                        category="forbidden_phrase",
                        excerpt=_excerpt_for(raw_lines, line, match.group(0)),
                        severity=meta["severity"],
                        detail=f'Suspect phrase "{match.group(0)}" ({meta["description"]}).',
                        hint=meta["hint"],
                    )
                )
    return findings


def detect_antithesis(sentences: list[tuple[str, int]], raw_lines: list[str]) -> list[Finding]:
    hits: list[tuple[str, int, str]] = []
    for sentence, line in sentences:
        for pattern in _ANTITHESIS_PATTERNS:
            match = pattern.search(sentence)
            if match:
                hits.append((sentence, line, match.group(0)))
                break
    if len(hits) < 3 or len(hits) / max(len(sentences), 1) < 0.03:
        return []
    related = [line for _, line, _ in hits]
    percent = 100 * len(hits) / max(len(sentences), 1)
    findings = []
    for sentence, line, matched in hits:
        findings.append(
            Finding(
                line=line,
                category="antithesis_repetition",
                excerpt=_excerpt_for(raw_lines, line, matched),
                severity="critical",
                detail=(
                    f'Negation-then-affirmation contrast used {len(hits)} times '
                    f"({percent:.1f}% of sentences)."
                ),
                related_lines=related,
                hint=(
                    "Keep a contrast only where the reader plausibly believes the wrong thing "
                    "or the facts need the distinction. Rewrite the rest as direct positive "
                    "statements, using only content already in the source."
                ),
            )
        )
    return findings


def detect_transitions(
    sentences: list[tuple[str, int]], raw_lines: list[str], profile: dict[str, float]
) -> list[Finding]:
    hits: list[tuple[str, int]] = []
    for sentence, line in sentences:
        if _TRANSITION_RE.match(sentence.strip()):
            hits.append((sentence, line))
    if len(hits) < 3 or len(hits) / max(len(sentences), 1) < profile["transition_ratio"]:
        return []
    related = [line for _, line in hits]
    findings = []
    for sentence, line in hits:
        opener = _TRANSITION_RE.match(sentence.strip()).group(0)
        findings.append(
            Finding(
                line=line,
                category="transition_overuse",
                excerpt=_excerpt_for(raw_lines, line, opener),
                severity="warn",
                detail=f'Sentence opens with "{opener}"; transitions open {len(hits)} sentences.',
                related_lines=related,
                hint=(
                    "Remove the transition where the logic is clear from the order. Keep it "
                    "only where the reader would otherwise misread the relationship."
                ),
            )
        )
    return findings


def detect_template_headings(blocks: list[Block], raw_lines: list[str]) -> list[Finding]:
    findings = []
    for block in blocks:
        if block.kind != "heading":
            continue
        if not _TEMPLATE_HEADING_RE.match(block.text.strip()):
            continue
        findings.append(
            Finding(
                line=block.line,
                category="template_heading",
                excerpt=_excerpt_for(raw_lines, block.line, block.text),
                severity="info",
                detail=f'Heading "{block.text}" is a generic label.',
                hint=(
                    "For work documents, say what the section concludes or what question it "
                    "answers. Guides may keep descriptive headings; in an essay, a generic "
                    "heading can be an intentional choice."
                ),
            )
        )
    return findings


def detect_bold(masked_text: str, raw_lines: list[str], profile: dict[str, float]) -> list[Finding]:
    spans = [match for match in _BOLD_RE.finditer(masked_text)]
    non_space_chars = max(len(re.sub(r"\s", "", masked_text)), 1)
    density = len(spans) * 1000 / non_space_chars
    if len(spans) < 4 or density <= profile["bold_per_1000"]:
        return []
    first = spans[0]
    line = offset_to_line(masked_text, first.start())
    return [
        Finding(
            line=line,
            category="bold_overuse",
            excerpt=_excerpt_for(raw_lines, line, first.group(0)),
            severity="warn",
            detail=f"{len(spans)} bold spans, or {density:.1f} per 1,000 non-space characters.",
            hint=(
                "Keep bold for the few points that must stand out. Remove it from labels, "
                "whole sentences, and every list item unless the author's format requires it."
            ),
        )
    ]


def detect_emoji(masked_text: str, raw_lines: list[str]) -> list[Finding]:
    findings = []
    for index, line_text in enumerate(masked_text.split("\n"), start=1):
        matches = [m for m in _EMOJI_RE.finditer(line_text)]
        if not matches:
            continue
        symbols = [m.group(0) for m in matches if m.group(0) not in {"\ufe0f", "\u200d"}]
        if not symbols:
            continue
        findings.append(
            Finding(
                line=index,
                category="emoji",
                excerpt=_excerpt_for(raw_lines, index, "".join(symbols)),
                severity="warn",
                detail=f"{len(symbols)} emoji or pictograph symbol(s) on this line.",
                hint=(
                    "Remove decoration from work documents unless the author uses it "
                    "deliberately as part of their voice."
                ),
            )
        )
    return findings


def detect_em_dashes(
    masked_text: str, raw_lines: list[str], total_words: int, profile: dict[str, float]
) -> list[Finding]:
    matches = list(_EM_DASH_RE.finditer(masked_text))
    density = len(matches) * 1000 / max(total_words, 1)
    if len(matches) < 4 or density <= profile["em_dash_per_1000"]:
        return []
    lines = sorted({offset_to_line(masked_text, match.start()) for match in matches})
    first = matches[0]
    line = offset_to_line(masked_text, first.start())
    return [
        Finding(
            line=line,
            category="em_dash_overuse",
            excerpt=_excerpt_for(raw_lines, line),
            severity="warn",
            detail=f"{len(matches)} em dashes or spaced en dashes, or {density:.1f} per 1,000 words.",
            related_lines=lines,
            hint=(
                "Use a period, comma, colon, or parentheses where it does the job. Keep a dash "
                "only when the aside needs the interruption."
            ),
        )
    ]


def detect_low_burstiness(
    sentences: list[tuple[str, int]],
    raw_lines: list[str],
    profile: dict[str, float],
) -> list[Finding]:
    lengths = [float(word_count(sentence)) for sentence, _ in sentences if word_count(sentence) > 0]
    if len(lengths) < 10:
        return []
    cv = coefficient_of_variation(lengths)
    if cv >= profile["burstiness_cv"]:
        return []
    mean = statistics.fmean(lengths)
    line = sentences[0][1]
    return [
        Finding(
            line=line,
            category="low_burstiness",
            excerpt=_excerpt_for(raw_lines, line),
            severity="warn",
            detail=(
                f"Sentence lengths vary little: mean {mean:.1f} words, CV {cv:.2f} "
                f"over {len(lengths)} sentences."
            ),
            hint=(
                "When writing new text, let sentence length follow the content. When revising "
                "an existing document, do not change sentences for rhythm alone and do not "
                "insert short punchy lines as decoration."
            ),
        )
    ]


def detect_low_specificity(blocks: list[Block], raw_lines: list[str]) -> list[Finding]:
    findings = []
    for block in blocks:
        if block.kind != "paragraph":
            continue
        words = word_count(block.text)
        if words < 45:
            continue
        if re.search(r"\d", block.text):
            continue
        concrete = False
        if re.search(r"[\"“”]", block.text):
            concrete = True
        if not concrete:
            for match in _CAPITALIZED_RE.finditer(block.text):
                if _is_mid_sentence(block.text, match.start()):
                    concrete = True
                    break
        if concrete:
            continue
        abstract = _ABSTRACT_RE.findall(block.text)
        if len(abstract) < 2:
            continue
        findings.append(
            Finding(
                line=block.line,
                category="low_specificity",
                excerpt=_excerpt_for(raw_lines, block.line),
                severity="info",
                detail=(
                    f"Paragraph has {words} words, no numbers or named entities, and "
                    f"{len(abstract)} abstract terms."
                ),
                hint=(
                    "When writing new text, collect material instead of filling the paragraph "
                    "with generalities. When revising, do not add examples yourself; tell the "
                    "user what kind of material would make it concrete."
                ),
            )
        )
    return findings


def detect_repeated_sentence_lead(
    sentences: list[tuple[str, int]], raw_lines: list[str]
) -> list[Finding]:
    groups: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for sentence, line in sentences:
        tokens = [token.lower() for token in _LEAD_RE.findall(sentence)]
        if len(tokens) < 4:
            continue
        lead_tokens = tokens[:3]
        if all(token in _STOPWORDS for token in lead_tokens):
            continue
        groups[" ".join(lead_tokens)].append((line, sentence))
    findings = []
    total = max(len(sentences), 1)
    for lead, members in groups.items():
        if len(members) < 3 or len(members) / total < 0.08:
            continue
        related = [line for line, _ in members]
        for line, _sentence in members:
            findings.append(
                Finding(
                    line=line,
                    category="repeated_sentence_lead",
                    excerpt=_excerpt_for(raw_lines, line, lead),
                    severity="info",
                    detail=f'{len(members)} sentences open with the same three words ("{lead}").',
                    related_lines=related,
                    hint=(
                        "Reorder the clause, change the subject, or merge two sentences so the "
                        "opening follows the content. Do not add a rhetorical question or a "
                        "fragment just to break the pattern."
                    ),
                )
            )
    return findings


def detect_reading_load(
    blocks: list[Block],
    sentences: list[tuple[str, int]],
    raw_lines: list[str],
    profile: dict[str, float],
) -> list[Finding]:
    findings: list[Finding] = []
    for sentence, line in sentences:
        words = word_count(sentence)
        if words > profile["long_sentence"]:
            findings.append(
                Finding(
                    line=line,
                    category="long_sentence",
                    excerpt=_excerpt_for(raw_lines, line),
                    severity="info",
                    detail=f"{words} words in one sentence.",
                    hint=(
                        "Split it only if it carries two or more claims or the grammar tangles. "
                        "Do not cut it for length alone."
                    ),
                )
            )
        for match in _PARENTHETICAL_RE.finditer(sentence):
            inner = match.group(1)
            inner_words = word_count(inner)
            if inner_words >= 10 or (inner_words >= 6 and "," in inner):
                findings.append(
                    Finding(
                        line=line,
                        category="parenthetical",
                        excerpt=_excerpt_for(raw_lines, line, match.group(0)),
                        severity="info",
                        detail=f"Parenthetical aside with {inner_words} words.",
                        hint=(
                            "Move the content into the sentence, make it a separate sentence, or "
                            "keep it parenthetical only if it is genuinely optional."
                        ),
                    )
                )
        for match in _DOUBLE_NEGATION_RE.finditer(sentence):
            findings.append(
                Finding(
                    line=line,
                    category="double_negative",
                    excerpt=_excerpt_for(raw_lines, line, match.group(0)),
                    severity="info",
                    detail=f'Double negative: "{match.group(0)}".',
                    hint=(
                        "Rewrite it positively, then check that truth conditions did not change. "
                        "Leave it if the author uses the double negative for real nuance."
                    ),
                )
            )
        if (
            words >= 30
            and sentence.count(",") >= 3
            and re.search(r"\b(?:including|such as|namely|for example|e\.g\.)\b", sentence, re.I)
        ):
            findings.append(
                Finding(
                    line=line,
                    category="buried_list",
                    excerpt=_excerpt_for(raw_lines, line),
                    severity="info",
                    detail=f"A list-like sentence with {words} words and {sentence.count(',')} commas.",
                    hint=(
                        "Open it into bullets only if the items are genuinely parallel. Do not "
                        "format every item as a bold label."
                    ),
                )
            )
    for block in blocks:
        if block.kind == "paragraph" and word_count(block.text) > 170:
            findings.append(
                Finding(
                    line=block.line,
                    category="long_paragraph",
                    excerpt=_excerpt_for(raw_lines, block.line),
                    severity="info",
                    detail=f"Paragraph has {word_count(block.text)} words.",
                    hint="Break it where the topic changes. Do not split at a fixed word count.",
                )
            )
    return findings


# ---------------------------------------------------------------------------
# Baseline support
# ---------------------------------------------------------------------------


_CATEGORY_ONLY_KEY_CATEGORIES = {
    "low_burstiness",
    "antithesis_repetition",
    "transition_overuse",
    "bold_overuse",
    "em_dash_overuse",
    "emoji",
    "low_specificity",
    "repeated_sentence_lead",
}


def _identity_key(category: str, excerpt: str, detail: str = "") -> tuple[str, str]:
    """A baseline key that survives line shifts and edits elsewhere on the line.

    Count-based and whole-document findings key on the category alone. Phrase
    findings key on the matched phrase in Detail, not on the surrounding line.
    """
    if category in _CATEGORY_ONLY_KEY_CATEGORIES:
        return category, ""
    basis = detail or excerpt
    return category, re.sub(r"\s+", " ", basis).strip().lower()[:200]


def _load_baseline(path: str) -> dict | None:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"warning: baseline ignored ({exc})", file=sys.stderr)
        return None
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        print("warning: baseline ignored (expected a JSON object with a findings array)", file=sys.stderr)
        return None
    return data


def compute_baseline_diff(findings: list[Finding], baseline: dict) -> tuple[list[dict], dict[str, int]]:
    baseline_by_key: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for item in baseline.get("findings", []):
        if not isinstance(item, dict):
            continue
        key = _identity_key(
            str(item.get("category", "")),
            str(item.get("excerpt", "")),
            str(item.get("detail", "")),
        )
        baseline_by_key[key].append(item)
    for finding in findings:
        key = _identity_key(finding.category, finding.excerpt, finding.detail)
        bucket = baseline_by_key.get(key)
        if bucket:
            bucket.pop(0)
            finding.status = "persisting"
        else:
            finding.status = "new"
    resolved = [item for bucket in baseline_by_key.values() for item in bucket]
    summary = {
        "resolved": len(resolved),
        "new": sum(1 for finding in findings if finding.status == "new"),
        "persisting": sum(1 for finding in findings if finding.status == "persisting"),
    }
    return resolved, summary


# ---------------------------------------------------------------------------
# Analysis and output
# ---------------------------------------------------------------------------


def analyze(text: str, genre: str | None, experimental: bool) -> dict:
    raw_lines = text.split("\n")
    masked = mask_markdown(text)
    profile = GENRE_PROFILES[genre]
    blocks = parse_blocks(masked)
    sentences = _sentence_list(blocks)
    paragraphs = [block for block in blocks if block.kind == "paragraph"]
    all_paragraphs = paragraph_blocks(blocks)
    total_words = word_count(masked)

    findings: list[Finding] = []
    findings.extend(detect_forbidden_phrases(blocks, raw_lines))
    findings.extend(detect_antithesis(sentences, raw_lines))
    findings.extend(detect_transitions(sentences, raw_lines, profile))
    findings.extend(detect_template_headings(blocks, raw_lines))
    findings.extend(detect_bold(masked, raw_lines, profile))
    findings.extend(detect_emoji(masked, raw_lines))
    findings.extend(detect_em_dashes(masked, raw_lines, total_words, profile))
    findings.extend(detect_low_burstiness(sentences, raw_lines, profile))
    findings.extend(detect_low_specificity(blocks, raw_lines))
    findings.extend(detect_repeated_sentence_lead(sentences, raw_lines))

    if not experimental:
        findings = [f for f in findings if f.category not in EXPERIMENTAL_CATEGORIES]

    findings.sort(key=lambda f: (f.line, f.category, f.excerpt))

    lengths = [float(word_count(sentence)) for sentence, _ in sentences if word_count(sentence)]
    paragraph_counts = [len([s for s, _ in split_sentences_with_offsets(block.text)]) for block in paragraphs]
    bold_spans = list(_BOLD_RE.finditer(masked))
    emoji_symbols = [m for m in _EMOJI_RE.finditer(masked) if m.group(0) not in {"\ufe0f", "\u200d"}]
    em_dashes = list(_EM_DASH_RE.finditer(masked))

    stats = {
        "total_findings": len(findings),
        "by_category": dict(sorted({category: sum(1 for f in findings if f.category == category) for category in {f.category for f in findings}}.items())),
        "by_severity": {
            severity: sum(1 for f in findings if f.severity == severity)
            for severity in ("critical", "warn", "info")
        },
        "genre": genre,
        "experimental": experimental,
        "total_words": total_words,
        "total_sentences": len(sentences),
        "total_paragraphs": len(paragraphs),
        "paragraph_sentence_counts": paragraph_counts,
        "paragraph_sentence_count_cv": coefficient_of_variation([float(value) for value in paragraph_counts]) if paragraph_counts else 0.0,
        "sentence_length": {
            "mean": statistics.fmean(lengths) if lengths else 0.0,
            "stdev": statistics.pstdev(lengths) if len(lengths) > 1 else 0.0,
            "cv": coefficient_of_variation(lengths),
        },
        "structural": {
            "bold_span_count": len(bold_spans),
            "bold_per_1000_chars": len(bold_spans) * 1000 / max(len(re.sub(r"\s", "", masked)), 1),
            "emoji_symbol_count": len(emoji_symbols),
            "em_dash_count": len(em_dashes),
            "heading_count": sum(1 for block in blocks if block.kind == "heading"),
            "bullet_count": sum(1 for block in blocks if block.kind == "bullet"),
            "table_row_count": sum(1 for block in blocks if block.kind == "table"),
        },
    }

    paragraph_inventory = [
        {
            "number": index,
            "line": block.line,
            "kind": block.kind,
            "text": re.sub(r"\s+", " ", block.text).strip(),
        }
        for index, block in enumerate(all_paragraphs, start=1)
    ]

    result = {
        "stats": stats,
        "findings": findings,
        "paragraphs": paragraph_inventory,
        "raw_lines": raw_lines,
        "blocks": blocks,
        "sentences": sentences,
    }
    if reading_load := detect_reading_load(blocks, sentences, raw_lines, profile):
        reading_load.sort(key=lambda f: (f.line, f.category))
        result["reading_load"] = reading_load
    else:
        result["reading_load"] = []
    return result


def print_text(
    args: argparse.Namespace,
    analysis: dict,
    baseline_summary: dict[str, int] | None,
) -> None:
    stats = analysis["stats"]
    findings: list[Finding] = analysis["findings"]
    raw_lines: list[str] = analysis["raw_lines"]

    print(
        f"{args.file}: {stats['total_findings']} finding(s) "
        f"({stats['total_words']} words, {stats['total_sentences']} sentences, genre={stats['genre'] or 'default'})"
    )
    if not findings:
        print("No suspicious patterns found.")
    for finding in findings:
        status = f" [{finding.status}]" if finding.status else ""
        print(f"\nL{finding.line} [{finding.severity}]{status} {finding.category}")
        print(f"  Detail : {finding.detail}")
        print(f"  Excerpt: {finding.excerpt}")
        print(f"  Fix    : {finding.hint}")

    reading_load: list[Finding] = analysis.get("reading_load", [])
    if args.reading_load:
        print(f"\n=== Reading load ({len(reading_load)} signal(s); not part of the score) ===")
        if not reading_load:
            print("No lengthy or tangled spots flagged.")
        for finding in reading_load:
            print(f"\nL{finding.line} [{finding.severity}] {finding.category}")
            print(f"  Detail : {finding.detail}")
            print(f"  Excerpt: {finding.excerpt}")
            print(f"  Fix    : {finding.hint}")

    if baseline_summary:
        print(
            "\nBaseline: "
            f"resolved {baseline_summary['resolved']} / "
            f"new {baseline_summary['new']} / "
            f"persisting {baseline_summary['persisting']}"
        )

    paragraphs = analysis["paragraphs"]
    print(f"\n=== Paragraph-by-paragraph review ({len(paragraphs)} items; required when revising) ===")
    print(
        "For each item, name any phrase that makes the reader stop and ask what it means, "
        "then say what it refers to. Write 'N: none' when there is nothing. Finish the whole "
        "list before editing."
    )
    for item in paragraphs:
        text = item["text"]
        if len(text) > 150:
            text = text[:147].rstrip() + "..."
        print(f"[{item['number']}] L{item['line']} {item['kind']}: {text}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Detect common AI-writing tells in English prose (a helper, not a CI gate)."
    )
    parser.add_argument("file", help="Markdown or plain-text file to inspect")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    parser.add_argument(
        "--baseline",
        metavar="PREV.json",
        help="Compare with an earlier --json output and mark findings new, persisting, or resolved",
    )
    parser.add_argument(
        "--genre",
        choices=("business", "essay", "tech"),
        help="Use thresholds suited to this genre",
    )
    parser.add_argument(
        "--experimental",
        action="store_true",
        help="Also run the less reliable detectors (low specificity, repeated sentence openings)",
    )
    parser.add_argument(
        "--reading-load",
        action="store_true",
        help="Also list long sentences, heavy parentheses, double negatives, and similar spots",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    text = read_source_file(args.file)
    analysis = analyze(text, args.genre, args.experimental)

    findings: list[Finding] = analysis["findings"]
    baseline_summary = None
    resolved: list[dict] = []
    if args.baseline:
        baseline = _load_baseline(args.baseline)
        if baseline is not None:
            resolved, baseline_summary = compute_baseline_diff(findings, baseline)

    if args.json:
        payload = {
            "file": args.file,
            "stats": analysis["stats"],
            "findings": [finding.to_dict() for finding in findings],
            "paragraphs": analysis["paragraphs"],
        }
        if args.reading_load:
            payload["reading_load"] = [finding.to_dict() for finding in analysis["reading_load"]]
        if baseline_summary is not None:
            payload["baseline"] = {
                **baseline_summary,
                "resolved_findings": resolved,
            }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_text(args, analysis, baseline_summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
