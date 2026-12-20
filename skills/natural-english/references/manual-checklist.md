# Manual checklist (when lint cannot run)

Use this when Python is unavailable and `scripts/lint.py` cannot run (for example, in a browser chat). The repair logic is the same as in `SKILL.md`. For every spot you find, record whether you fixed it or kept it with a reason (`SKILL.md` section 4).

You do not need to run every check at full effort each time. Start with sections 1–3, then continue to 4–9 for a document that concerns you. When revising an existing document, section 10 is mandatory.

## 1. Phrases common in AI-written prose

Look for these. Most can be deleted without changing meaning; if deleting breaks the sentence, replace the phrase using only the source's content. Keep it if it is part of a name or a quotation.

- Stock openings and closings: "In today's fast-paced world," "In the digital age," "At the end of the day," "It goes without saying," "Let's dive in," "In conclusion," "In summary," "All in all," "By the end of this article," "Here's what you'll learn"
- Hype and borrowed business metaphors: "game-changer," "a testament to," "cutting-edge," "state-of-the-art," "seamless," "robust," "leverage," "unlock," "empower," "elevate," "delve into," "landscape," "realm," "tapestry," "journey," "north star," "move the needle," "low-hanging fruit," "circle back," "double-click on," "table stakes"
- Hedges and throat-clearing: "It is important to note," "It is worth noting," "It can be argued," "Arguably," "Needless to say," "It seems that," "May potentially," "In some cases," "Generally speaking," "Cannot be overstated"
- Filler: "very," "really," "quite," "extremely," "truly," "actually," "literally," "basically," "ultimately," "overall," "in fact," "clearly," "obviously"
- Wordy stock phrases: "in order to," "due to the fact that," "at this point in time," "has the ability to," "in terms of," "when it comes to," "with regard to," "prior to," "the fact that," "a large number of," "make a decision"
- Meta-commentary: "In this article," "In this section, we," "This guide will," "As we'll see," "As mentioned earlier"

One or two occurrences of a common word such as "overall" or "important" can be natural. Look for clustering.

## 2. Jargon and borrowed phrasing

Replace figures of speech and imported idioms with what happens, using the source's words and keeping certainty unchanged.

- "Move the needle" → say what metric should change and by how much, if the source says
- "Low-hanging fruit" → "the work that can start now" or the concrete item
- "North star" / "guardrails" → the goal or the constraint in plain words
- "Double-click on" → "examine," or say what will be checked
- "Surface" (as a verb) → "raise," "mention," "report"
- "The system wants to..." / "The data tells us..." → say what the system does or what the data shows
- "The implementation of X" → "we will implement X" (only if the source names who)
- "The handling of duplicate registrations" → "fix this so the same user cannot register twice"

If the source does not settle which plain description is right, do not change it; list the readings and ask.

## 3. Negation and contrast

If "not X but Y," "not just X, but Y," or "it's not X, it's Y" appears three or more times, or negation-then-restatement sentences appear four or more times, suspect overuse. Handle each one as in `SKILL.md` section 3:

- A sentence heading off an objection nobody raised can usually be deleted whole.
- "A is not B. It is C." loses the negation and keeps the positive claim.
- Negation that narrows meaning, corrects a common error, gives a caution, or explains a difference stays.

## 4. Sentence length

Check whether sentences in each paragraph are nearly all the same length. When writing new text, let length follow the content. When revising, do not change sentences for rhythm alone and do not insert short punchy lines. Split any sentence that carries two or more claims.

## 5. Paragraphs

Check whether every paragraph has the same number of sentences. Match paragraph length to the weight of the topic. If many paragraphs open with "However," "Moreover," "Additionally," or "Furthermore," remove the connector where the logic already makes the connection.

## 6. Repeated openings and sentence shapes

Look for three or more sentences in a row starting the same way, or three definitions or sections with the same structure. Reorder, change the subject, or merge two sentences. Do not add a rhetorical question or a fragment just to break the pattern.

## 7. Em dashes and bold

Check for a run of em dashes and for bold in every paragraph or on every list item. Replace dashes with periods, commas, colons, or parentheses where they fit. Keep bold for the few points that must stand out.

## 8. Paragraphs with only generalities

Look for paragraphs with no names, numbers, or examples. When writing new text, gather material. When revising, do not add examples yourself; tell the user what would make the paragraph concrete (`SKILL.md` section 3).

## 9. Readability

Check the items in `SKILL.md` section 5 "Readability review" by eye. Pay particular attention to double negatives (confirm truth conditions after rewriting), long sentences with two or more claims, buried lists of three or more items, long parenthetical asides, and nominalizations that hide the actor.

## 10. Paragraph-by-paragraph review

In place of `scripts/paragraphs.py`, number every heading, bullet item, table row, and prose paragraph from top to bottom. For each item, write out anything matching the six reader-effort categories or the seven unclear-phrasing types in `SKILL.md` section 3, in the form "N: phrase → what it refers to." If nothing matches, write "N: none." Finish the whole list before editing.

## Structural review

Without `outline.py`, extract the headings and each paragraph's first sentence by hand and check the items in `SKILL.md` section 5 "Structural review."

## Convergence and finish

Stop on a state, not a count. Every spot is either fixed or kept with a reason, and fixing one thing has not created new spots. If the same issue recurs twice, rewrite the sentence or paragraph structure, or keep it with a reason.

At the end, replace `scripts/calques.py` by looking for business metaphors, anthropomorphisms, nominalizations, and weak verb-plus-noun phrases in the body, headings, tables, and bullets. Handle them as in `SKILL.md` section 6.

Finally, place the revision beside the original and check for facts, numbers, evaluations, or policies that are not in the source. In place of `scripts/newfacts.py`, check every number, date, and capitalized name in the revision against the original.
