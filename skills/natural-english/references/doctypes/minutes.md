# Meeting minutes: separate decisions and action items from the discussion

## The question these minutes answer

Minutes answer: what was decided, and who will do what by when. Recording what everyone said is not the goal. Most readers either missed the meeting or remember it vaguely; they need to confirm decisions and action items in under a minute. A chronological transcript buries decisions in the body and forces a full read.

## Required elements

- Meeting name, date and time, attendees, and pre-read material
- The basis of the record: whether there was a recording, whether the notes come from a transcript or memory, and how confident speaker attribution is
- Decisions
- Action items, each with an owner and a due date
- Items carried forward
- The substance of each agenda item

Put decisions, action items, and carried-forward items before the discussion body. If they stay buried, readers have to collect them themselves. If no owner or date was agreed, write "unassigned" or "no date set"; do not invent one. When revising existing minutes, do not add columns or sections that would mostly contain "unassigned," and do not change the section order without being asked (`SKILL.md` section 3).

## Structure

The order below is for writing new minutes. When revising, keep the existing order unless the user asks otherwise; if moving decisions forward would help, propose it.

1. Open with a short bullet list of meeting metadata, one item per line. Do not run metadata lines together as a paragraph.
2. Add one paragraph on the basis of the record: transcript accuracy, recording, how speakers were identified, where to send corrections. Readers use this to judge how far to trust attribution.
3. Put decisions, action items, and carried-forward items next. Decisions and carried-forward items can be bullets; action items work as a table or a bullet list with owner, task, and due date.
4. Give each agenda item its own section. The heading should say what was decided, not decided, or discussed. Use prose for the sequence of discussion. Do not give a two-line item the same space as a thirty-minute argument.
5. Optionally close with notes for the next meeting that say what will change next time, not a recap of the body.

For tone, decide and be consistent: minutes can be terse and use plain present or past tense. Keep a key quotation in the speaker's own words. Tidying "I told you that first" into "I would have preferred to hear that earlier" removes both the force and the evidence of how it was said.

## Quality criteria

- Reading the decisions list alone tells the reader what changed. "Continue to study" is not a decision; list it under carried-forward items.
- Every action item has an owner, a date, and a task. Good: "Mina: draft inventory-alert thresholds by July 18." Bad: "The team will look into alert thresholds."
- Speaker attribution matches the evidence. When a speaker was inferred from a transcript, mark it "(inferred: likely Sato)."
- Discussion stays in prose; only decisions and action items are bulleted, because discussion has cause and sequence. Keep bullet lists that are genuinely independent and meant to be scanned, such as a list of advice.
- When advice or criticism was given, record the response in a phrase ("accepted," "will take it back to the team"). Do not invent a response that is absent from the record.
- Keep the meeting's uneven weight: a five-minute confirmation and a thirty-minute argument should not get the same number of lines.

## Common AI failures

- **Summarizing every remark at equal weight**, so decisions sit at the same level as casual comments. Readers cannot tell what mattered.
- **Turning proposals or agreement into decisions.** "Sato proposed X and Suzuki agreed" is not "The group decided X" unless the record says the decision was made.
- **Writing all speakers with the same certainty**, either everyone asserting or everyone hedging.
- **Removing filler but keeping every word of rambling.** "So on that point, maybe if we could take it back and look at it internally and then come back to you" becomes "will take it back, review it, and follow up."

## Related principles

- Principle 10 (certainty): the limits of the record and confidence in attribution are central to minutes.
- Principle 3 (prose for causes and sequences): do not turn the discussion into a bullet list.
- Principle 2 (headings state the conclusion): "Agenda item 1" becomes what happened on that item.
- Principle 7 (proportion): give a quick item one line and a substantial item more.
- Principle 6 (bold): if you highlight a key quotation, bold only the core of it, if at all.

## Template

```
# StockFlow weekly development sync (2026-07-10)

- Time: 2026-07-10, 10:00–10:30
- Present: Mina Sato (PM), Ken Suzuki (backend), Aya Mori (design)
- Pre-read: June false-positive list for inventory alerts

Basis of record: no recording; compiled from Sato's notes. Speaker attribution is mostly confident; inferred attributions are marked "(inferred)." Send corrections as comments on this document.

## Decisions
- Base alert thresholds on inventory turnover instead of stock count.

## Action items
- Sato: draft turnover-based thresholds by July 18.
- Suzuki: estimate the change scope for the current alert logic by July 15.

## Carried forward
- Whether to consolidate notifications in Slack is undecided. Mori will bring a design view next time.
```

## Example: turning a run-on recap into minutes with the decision first

Source:

> Sato explained the inventory alert. The current threshold produces too many false positives. Suzuki proposed using inventory turnover instead. Mori agreed. In the end they will discuss the decision again next time.

Revision:

> The inventory alert was carried forward to the next meeting without a decision. Sato explained that the current threshold produces too many false positives. Suzuki proposed using inventory turnover, and Mori agreed.
>
> Carried forward
> - Inventory alert (discuss again next time)

The revision moves the outcome to the front and leaves the sequence behind it. It adds no decision, owner, or date beyond the source. The original ends by saying the decision was deferred; the revision keeps that fact.
