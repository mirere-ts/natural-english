# natural-english

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

An [Agent Skill](https://code.claude.com/docs/en/skills) that helps AI write and revise work documents in clear, natural English. It covers reports, meeting minutes, internal guides, research memos, proposals, slide outlines, technical articles, PR descriptions, emails, and blog posts or essays.

This is a fork of [coji/natural-japanese](https://github.com/coji/natural-japanese), reworked for English. The original skill's core rules are kept: do not add facts, do not change certainty, and let a script flag suspicious wording while the agent decides in context.

## What it changes

| Before | After |
|---|---|
| The job only wants "rows that have not been settled yet." | The job only wants rows that have been neither checked in nor canceled. |
| We are not sweeping reminder failures under the rug. | If even one Slack reminder fails to send, the cancellation for that run is not executed. |
| This change moves the team's center of gravity. | This change shifts who owns which area. (Read from the ownership table; if you meant priorities, the wording should say so.) |

The first two examples are adapted from the original project's README. The third shows the rule for vague phrasing: say what happens, using only facts the source supports, and report the reading when context resolves an ambiguous metaphor.

The pass also:

- removes stock phrases, hype, borrowed business metaphors, and throat-clearing
- breaks the "not X but Y" and "it's not X, it's Y" habit
- cuts bolding, emoji, and em dashes that decorate instead of inform
- checks structure and readability paragraph by paragraph
- lists any number, date, or name that appears only in the revision, so new facts can be removed

## Install

With the [skills](https://github.com/vercel-labs/skills) CLI, which works with Claude Code, Cursor, Codex, and other agents:

```bash
npx skills add mirere-ts/natural-english
```

Follow the prompts to choose the skill and the agent. See the [skills CLI docs](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add) for details.

Then ask the agent to "make this clearer," "turn this into minutes," or "remove the AI-sounding parts." To get a score and reasons without changing the file, use `/natural-english score <file>`.

<details>
<summary>Other ways to install (plugin, AGENTS.md, manual)</summary>

Cursor local plugin:

```bash
rm -rf ~/.cursor/plugins/local/natural-english
mkdir -p ~/.cursor/plugins/local/natural-english
cp plugin.json ~/.cursor/plugins/local/natural-english/
cp -R skills ~/.cursor/plugins/local/natural-english/
```

Restart Cursor or run `Developer: Reload Window`. The skill appears under Customize → Skills.

Through OpenSkills and `AGENTS.md`:

```bash
npx openskills install mirere-ts/natural-english
npx openskills sync
```

Claude Code plugin:

```
/plugin marketplace add mirere-ts/natural-english
/plugin install natural-english@natural-english
```

Manual install: download `natural-english.skill` from [Releases](https://github.com/mirere-ts/natural-english/releases) and unpack it into your agent's skills directory.

</details>

## What the skill protects

When revising, the skill does not add facts, numbers, dates, names, opinions, or policies that are not in the source, and it does not change how certain the source is. "We will discuss it again" does not become "We agreed." After editing, `newfacts.py` lists new numbers, dates, and proper names so they can be checked; the agent still reads for ordinary nouns, certainty, and attribution, which the script cannot catch.

## What it is not good at

- The linter is a collection of pattern checks. Domain terms, quotations, product names, and deliberate voice can trigger it. Findings are leads, not verdicts; the skill says so and records why each one was fixed or kept.
- The `--experimental` detectors (paragraphs with no specifics, repeated sentence openings) are noisy and should start a closer read, not decide the pass.
- `newfacts.py` catches new numbers, dates, and names only. It misses details added with ordinary words, changes in certainty or speaker, and a single-word name that appears only at the start of a sentence.
- No large English-language evaluation has been run for this fork yet. The rules and thresholds come from the original project's design and from inspection of typical AI-written English; treat score bands as a reading aid, not a measurement.

## How the checks work

Suspicious spots are detected by [`lint.py`](./skills/natural-english/scripts/lint.py), and the agent decides whether to change them. All scripts use only the Python standard library; there is nothing to install.

```bash
python3 skills/natural-english/scripts/lint.py draft.md                   # suspicious phrases and how to fix them
python3 skills/natural-english/scripts/lint.py draft.md --genre tech      # thresholds for technical writing
python3 skills/natural-english/scripts/lint.py draft.md --reading-load    # long sentences, heavy parentheses, double negatives
python3 skills/natural-english/scripts/lint.py draft.md --experimental    # noisier detectors, off by default
python3 skills/natural-english/scripts/outline.py draft.md                # headings and each paragraph's first sentence
python3 skills/natural-english/scripts/terms.py draft.md                  # acronyms and capitalized terms on first use
python3 skills/natural-english/scripts/paragraphs.py draft.md             # numbered list for paragraph-by-paragraph review
python3 skills/natural-english/scripts/calques.py draft.md                # metaphor, anthropomorphism, nominalization candidates
python3 skills/natural-english/scripts/newfacts.py original.md revised.md # numbers, dates, names found only in the revision
python3 skills/natural-english/scripts/newfacts.py --git revised.md       # same, against the last commit
```

Lint JSON output can be fed back to track whether findings were resolved, persisted, or newly introduced:

```bash
python3 skills/natural-english/scripts/lint.py draft.md --json > /tmp/lint-before.json
# edit draft.md
python3 skills/natural-english/scripts/lint.py draft.md --json --baseline /tmp/lint-before.json
```

The rules and the working procedure are in [`SKILL.md`](./skills/natural-english/SKILL.md). Document-type guidance is in [`references/doctypes/`](./skills/natural-english/references/doctypes/), scoring is in [`references/diagnose.md`](./skills/natural-english/references/diagnose.md), and the fallback for environments without Python is in [`references/manual-checklist.md`](./skills/natural-english/references/manual-checklist.md).

For development, run the fixture check and the unit tests:

```bash
./dev/check-fixtures.sh
python3 -m unittest discover -s dev -p 'test_*.py'
```

Enable the pre-commit hook with `git config core.hooksPath .githooks`.

## Differences from natural-japanese

- The rules, examples, and document-type references are rewritten for English prose rather than translated from Japanese.
- The Japanese morphological linter (`sudachipy`) is replaced by English phrase and structure checks using the standard library.
- `calques.py` looks for English business metaphors, anthropomorphism, nominalizations, and weak verb-plus-noun phrases instead of Japanese loan translations.
- The `critical-thinking` skill and the Japanese research corpus are not included in this fork. The [original repository](https://github.com/coji/natural-japanese) has both.

## Credits and license

Adapted from [coji/natural-japanese](https://github.com/coji/natural-japanese) by coji, used under the MIT License. This English edition is maintained at [mirere-ts/natural-english](https://github.com/mirere-ts/natural-english). See [LICENSE](./LICENSE).
