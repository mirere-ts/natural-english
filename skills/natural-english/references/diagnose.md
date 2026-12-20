# Diagnosis mode (score): return a score and reasons without rewriting

Diagnosis mode changes nothing in the document. It returns only three things: a score, what drives it, and what to fix first if the user wants a revision. Use it for requests such as "Does this sound AI-written?" or "Score how AI-sounding this is." If the user then asks for a rewrite, switch to the normal pass in `SKILL.md` sections 1–7.

## Three depths

For diagnosis, quick / full / exp controls how deep the inspection goes. There is no editing stage, so these differ from the execution modes in `SKILL.md`; where they conflict, this section wins.

- **quick** (default): run `lint.py --json` once (with `--genre` if known) and skim the headings and each paragraph's first sentence. Do not use subagents. About 30 seconds.
- **full**: in addition to quick, run `outline.py` and `terms.py` and fold the structural review, readability review, and document-type check (`SKILL.md` section 5) into the judgment. Subagents may read parts of a long document only when that clearly saves time. Do not run a convergence loop; this is one evaluation. A few minutes.
- **exp**: full plus `lint.py --experimental`, which adds `low_specificity` and `repeated_sentence_lead`. These detectors look past surface wording for paragraphs that stay abstract and for repeated sentence openings. They are noisier, so use them as evidence, not as a verdict.

## How the score is built: machine base plus judgment adjustment

The score runs from 0 to 100 and measures naturalness: higher means more natural, with fewer AI tells. State the direction when you return it. Build the score in two layers and always disclose both.

**Machine base (deterministic).** Start at 100 and subtract lint findings normalized by document length. Severities are critical, warn, and info.

```
penalty = (critical * 8 + warn * 4 + info * 0.5) * (1000 / max(word_count, 1000))
machine_base = max(100 - penalty, 20)
```

`word_count` is the number of words in the masked body text (Markdown syntax and code excluded), as reported in the lint JSON `stats.total_words`. Shorter documents give each finding more weight; in longer documents the score depends on density more than count. The coefficients make one critical finding worth two warnings or sixteen infos. The floor of 20 keeps mechanical findings alone from driving a score to zero. In exp, include the experimental findings in the same formula using their reported severities. If the body is empty or shorter than 80 words, return no score and say the document is too short to diagnose.

**Judgment adjustment (up to ±15 points).** In full and exp, adjust for structural and readability problems that lint cannot see, and for lint findings that are natural in context (return those points). Deduct for patterns such as:

- every section having the same shape
- bullets whose items have no logical relationship
- certainty not distinguished between known, inferred, and unknown
- a report that never says what should happen next
- a ranking imposed on items that are genuinely parallel

Do not adjust in quick; use the machine base as-is and say that the quick score is coarse. Clamp the final score to 0–100: `min(max(score, 0), 100)`. An upward adjustment never takes a machine base of 100 above 100.

The score includes judgment and can move a few points for the same document. It is not a CI gate. Add that note to the result.

## Bands and wording

| Score | Band | How to say it |
|---|---|---|
| 90–100 | Natural | Almost no AI tells. Any findings are matters of taste. |
| 70–89 | Minor | A few habits remain, but readers are unlikely to think "AI-written." |
| 50–69 | Needs work | Clear AI tells in either surface wording or structure. Worth fixing. |
| 0–49 | Strong | Many categories fire strongly. Recommend a rewrite. |

## Output format

1. The score and band, with the machine base and the judgment adjustment shown separately.
2. Three to five main reasons, written as concrete observations rather than category names: "The 'not X but Y' contrast appears in 4% of sentences and gives the piece a mechanical rhythm (L12 and elsewhere)," with a representative line number and one sentence on why it reads as AI-written.
3. If the user wants to fix it, two or three changes in order of effect. Do not make them here. End with "Would you like a rewrite (quick or full)?"

Write the reasons in the document's context; do not copy lint's Detail field. When there are many findings, do not list them all; keep the ones that moved the score most.
