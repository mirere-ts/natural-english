# AGENTS.md

This repository distributes the `natural-english` Agent Skill. The skill lives in `skills/natural-english/` and contains `SKILL.md`, `references/`, `scripts/`, and `assets/`. It is an English-language fork of [coji/natural-japanese](https://github.com/coji/natural-japanese).

## About the skill

`natural-english` helps agents write and revise work documents in clear, natural English: reports, meeting minutes, internal guides, research memos, proposals, slide outlines, technical articles, PR descriptions, emails, and essays. It also removes habits that make prose read as AI-written.

The design rests on three points:

- When revising, never add facts, numbers, opinions, or policies absent from the original, and never change the degree of certainty. At the end, `newfacts.py` lists numbers, dates, and names that appear only in the revision.
- Suspicious wording is detected mechanically by `skills/natural-english/scripts/lint.py`, and the agent decides whether to change it from context. Each finding carries a repair hint.
- Before writing, settle the reader, the main message, and the headings. While writing, follow the twelve principles in `SKILL.md` section 2.

Rules and procedure live in [`SKILL.md`](./skills/natural-english/SKILL.md). `references/` holds only document-type guidance (`doctypes/`), diagnosis scoring (`diagnose.md`), and the fallback for environments without Python (`manual-checklist.md`).

## Layout

```
skills/natural-english/
  SKILL.md
  references/
    diagnose.md
    manual-checklist.md
    doctypes/{minutes,report,guide,memo,slide}.md
  scripts/
    textcore.py      shared Markdown, sentence, and block helpers
    lint.py          phrase, rhythm, and decorative-pattern detector
    outline.py       headings, paragraph leads, bullet groups
    terms.py         acronyms and capitalized terms on first use
    paragraphs.py    numbered paragraph inventory
    calques.py       metaphor, anthropomorphism, nominalization candidates
    newfacts.py      facts present only in the revision
    fixtures/        ai-smelly.md and natural.md
  assets/style-profile-template.md
dev/
  check-fixtures.sh
  test_scripts.py
```

All scripts use only the Python standard library. Run them with `python3`; `uv run` also works.

## Running the checks

```bash
python3 skills/natural-english/scripts/lint.py path/to/draft.md                # findings with repair hints
python3 skills/natural-english/scripts/lint.py path/to/draft.md --json         # machine-readable output
python3 skills/natural-english/scripts/lint.py path/to/draft.md --genre tech   # genre-specific thresholds
python3 skills/natural-english/scripts/lint.py path/to/draft.md --baseline prev.json
python3 skills/natural-english/scripts/lint.py path/to/draft.md --reading-load
python3 skills/natural-english/scripts/lint.py path/to/draft.md --experimental
python3 skills/natural-english/scripts/outline.py path/to/draft.md
python3 skills/natural-english/scripts/terms.py path/to/draft.md
python3 skills/natural-english/scripts/paragraphs.py path/to/draft.md
python3 skills/natural-english/scripts/calques.py path/to/draft.md
python3 skills/natural-english/scripts/newfacts.py original.md revised.md
```

Tests:

```bash
./dev/check-fixtures.sh
python3 -m unittest discover -s dev -p 'test_*.py'
```

`dev/check-fixtures.sh` checks exact finding counts for the two fixtures. When you intentionally change a detector rule or a fixture, update the expected counts at the top of the script and the matching assertions in `dev/test_scripts.py`.

The pre-commit hook (`git config core.hooksPath .githooks`) runs the fixture check when `lint.py`, `textcore.py`, or fixture files are staged.

## Changing rules or detectors

- Keep detection deterministic and free of third-party dependencies.
- Keep the division of labor: scripts report candidates with evidence and a repair hint; `SKILL.md` makes the agent judge in context. Do not turn a lint rule into an automatic rewrite.
- A new detector category needs a place in `SKILL.md` section 4, `references/manual-checklist.md`, and at least one test.
- Baseline identity keys are category-only for count-based findings and phrase-based for `forbidden_phrase` and `template_heading`. Keep new categories on the correct side so `--baseline` stays stable when lines move.
- Do not add phantom content to examples. The examples in `SKILL.md` and `references/doctypes/` are meant to demonstrate the no-added-facts rule.

## Versioning

The version is stored in three files: `plugin.json` (Cursor), `.claude-plugin/plugin.json`, and `.claude-plugin/marketplace.json`. Update all three, then push a `v<version>` tag. The release workflow runs the fixture check and unit tests, builds `natural-english.skill`, and attaches it to the GitHub Release.
