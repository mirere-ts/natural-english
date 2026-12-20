# Slide outlines: the messages alone should carry the argument

## The question a slide outline answers

A slide outline answers: if a listener reads only the messages from top to bottom, does the argument reach the conclusion? Assume each slide gets a few seconds and that most people read only the title and the one prominent sentence. Put the full claim in the message; let the evidence bullets support it. This file covers structure and the role of each element. Sentence-level rules come from `SKILL.md` section 2.

## Required elements

Every slide has three parts:

- **Title**: the topic of the slide. A short noun phrase is fine.
- **Message**: the slide's conclusion in one declarative sentence. Place it directly under the title, where it is read first. One sentence, about 12–18 words. If the message keeps growing, cut to the single point the slide must make and move the rest into evidence or onto another slide.
- **Evidence**: bullets that support the message. Prefer numbers and specific cases; do not restate a generality in other words. Use as many bullets as the slide's weight warrants; one is fine.

## Structure

Use three parts overall: setup (the problem and the goal), body (evidence in no more than three groups), and conclusion (what you want the listener to do). Four or more body groups leave the listener unable to tell which is the argument and which is support. When you have more than three groups, develop the main two or three and summarize the rest on one slide (`SKILL.md` principle 7).

The most useful check is to read the messages alone from first to last (`SKILL.md` section 5):

- Does the argument hold?
- Does each message state a conclusion?
- Do three slides in a row use the same sentence shape?
- Do important and minor slides differ in weight?
- Does the final slide connect to the action you want?

If the messages alone do not hold, no amount of tidying the evidence will fix it.

When writing the outline as text, keep each slide to a title, a message, and a few bullets. Do not insert explanatory paragraphs between slides; that is the main difference from other document types. Because prose is unavailable, the message must carry the information. Do not format labels such as "Title:" or "Message:" in bold, and do not bold all the bullets: emphasis applied everywhere stops working and makes the page noisy.

## Quality criteria

- Each message is one sentence, about 12–18 words. Not a list of topics ("A, B, and C remain unclear").
- Each message states a conclusion ("The trial cut input time in half"), not a label ("New feature overview").
- Reading only the messages follows the argument from problem to recommendation, even if every evidence slide is skipped.
- Evidence is specific: numbers, tests, cases. Not "benefits are expected."
- Slide density varies with importance. If every slide has the same number of bullets, the difference in weight disappears.
- The final slide states what the listener should decide or do. It is not a thank-you slide.

## Common AI failures

- **Messages that are labels.** "Benefits of adoption" or "Looking ahead" leaves the claim hidden until all the evidence is read.
- **Placeholders left in a finished outline.** "[Service name]" and "[Estimated cost]" are working gaps, not content. Ask the user before filling them.
- **Exactly three bullets on every slide**, so important and minor slides look the same.

## Related principles

- Principle 1 (lead with the conclusion): the message is the slide's conclusion, not a preface or a recap of the agenda.
- Principle 2 (headings): a slide title can be a label; the message must be a conclusion.
- Principle 3 (prose for causes): in slides, evidence is bullets by design; the message can carry the causal link.
- Principle 7 (proportion): limit the body to a few groups, develop key evidence, keep minor evidence to a line.
- Principle 12 (close): the final slide asks for the decision or action.

## Example: a sales-enablement tool proposal

Material: sales reps currently enter the same deal information in the CRM and in the quoting system, averaging 12 minutes of duplicate work per deal. A new tool syncs CRM entries to the quoting system automatically, removing that duplicate entry. A pilot with three teams cut work time by an average of 1.8 hours per rep per week after four weeks.

Label-only version:

> Title: New sales enablement tool
> Message: Benefits of adopting the new tool
> - Improves efficiency
> - Makes information sharing smoother
> - Expected to raise customer satisfaction

Conclusion-first version:

> Title: Duplicate deal entry
> Message: A pilot that removed duplicate entry cut 1.8 hours of work per rep per week
> - Reps enter the same deal information in the CRM and the quoting system, averaging 12 minutes of duplicate work per deal
> - The new tool syncs CRM entries to the quoting system and removes that duplicate entry
> - In a pilot with three teams, work time fell by an average of 1.8 hours per rep per week after four weeks

The label version leaves the reader unable to tell how much better anything gets, and its evidence is generic. The conclusion version uses only the supplied numbers and keeps the message's 1.8 hours identical to the evidence. If the message rounded the number up, it would contradict the bullet. Because the result comes from a three-team pilot, it says "a pilot cut," not "this will cut work everywhere."

The opening slide shows the same difference. An "Agenda" slide with "Current problems / Proposal / Rollout schedule" tells the listener nothing. An agenda that previews the conclusion ("A pilot cut duplicate entry by 1.8 hours per rep per week, so we propose rolling it out to all teams") tells the listener what to listen for.

## When material is missing, ask before filling

Slide requests often arrive without company names, costs, or rollout dates. A placeholder outline looks finished and causes a large rework later. When you find a gap, ask the user for the number or name before inserting it. If the user cannot supply it, put `[VERIFY]` there and say it must be replaced.

For a one-line request such as "Make a deck about X," agree on the message candidates and the number of body groups before writing evidence. Changing the structure early costs far less than rebuilding a full deck.

## Let the number of slides follow the number of conclusions

If you pick a slide count first, you end up with filler slides or slides stuffed with claims. Count the evidence groups first, then add the setup and conclusion slides. Two groups do not need a three-part body; one of the parts would be padding.
