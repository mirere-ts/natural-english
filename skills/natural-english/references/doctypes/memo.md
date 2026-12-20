# Research memos and discussion papers: state the decision first

## The question a memo answers

A research memo answers: how much is known about this question, what remains undecided, and what should the reader decide or discuss? It differs from minutes, which record what happened, and from a report, which delivers findings as established information. Write a memo before the conclusion has hardened, to draw out a decision or a discussion. It needs both a provisional conclusion and the open questions.

## Required elements

- The central claim in the title or first sentence: "We should X" or "X is the bottleneck," not "Considerations on X"
- A scope and an out-of-scope note. Out-of-scope items may only come from the material or the user's words; do not invent exclusions that make the memo look complete.
- What the reader is being asked to decide, stated early
- Background, then the problem, options or points, open questions, and the writer's current leaning
- The writer's current view on the open questions, clearly marked as a view ("At this point I lean toward...")

## Structure

State the main claim and the decision needed first. Even if the conclusion is not settled, call it the current view and put it up front. A memo that makes the reader read to the end to find the point fails anyone who stops halfway.

- **Title and first sentence must stand alone.** Do not use internal names ("Option A," "the second proposal") before the body explains them. Say "moving paper claims to a web form," not "adopting Option A."
- **Definitions belong in the prose**, not a glossary. Do not start three consecutive paragraphs with "X is..."; vary by explaining first and naming afterward ("We call this route the normal-hours path").
- **Compare options on shared axes.** A table beats lists of pros and cons when the reader has to weigh options. Axes such as cost, speed, battery use, and reversibility let readers apply their own priorities. Mark cells that do not apply with "—"; do not fill them with "not applicable" or "no data available."
- **Scope and non-scope.** A reader who sees a question missing may suspect an oversight. One line on why something is excluded ("settled elsewhere," "not enough information this time") shows it was intentional. Do not invent such reasons.
- **Close on the decision you need**, not on a decision that has not been made.

## On the writer's view

The value of a memo is that open questions come with a provisional view ("At this point I lean toward option A"). A list of questions alone does not start a discussion.

That view belongs to the writer. When writing for a user, use only views present in the material or the user's words. If none is present, ask which way they lean. When revising, never add a view the source does not contain.

The same limit applies to plans: conditional decisions ("if we learn X, we should stop"), evaluation metrics, schedules, stop/go thresholds, and new processes. If the material lacks them, do not write them as the author's plan. Tell the user what is missing. A view is a position on a question, not a ranking of points ("top priority / next / later"). If the claim applies equally to every target, do not rank the targets. Organize open questions by kind before reaching for priority order.

## Quality criteria

- The title or first sentence alone tells the reader what the memo argues. "An examination of X" does not.
- Every open question carries the writer's current view. "Further study is needed" is not a view.
- Options are compared on axes the reader can use.
- The central claim rests on cases or numbers the writer checked, not on generalities. If the claim survives after removing all names and numbers, the material is thin.
- The reader can tell what to decide next.
- No plan, metric, or conditional judgment has been added beyond the material.

## Common AI failures

- **Organizing concepts with no primary evidence.** Paragraphs made of "It is generally considered..." and "An approach such as X can be effective..." would read the same if anyone wrote them. Choose the two or three points you have material for, develop them, and keep the rest short (`SKILL.md` principle 7).
- **Listing open questions with no view anywhere**, leaving the reader to form a position from scratch.
- **Inventing a plausible view or number** to fill the gap. Get the view from the material or the user.

## Related principles

- Principle 1 (lead with the conclusion): the title and first sentence carry the central claim.
- Principle 3 (prose for causes and sequences): use prose for background; use lists and tables only for genuinely parallel options and comparisons.
- Principle 10 (certainty): mark open questions as open, and mark the view as a view.
- Principle 11 (fact and opinion): separate evidence from the writer's leaning; "I think" and "I estimate" are different.

## Example: a concept memo for a disaster alert app

Material from the user: a county report found that municipal apps are opened far less often during disasters than their download counts suggest. The writer thinks the cause is that there is no reason to open the app in normal times. Options for notifications: push only, siren-linked, or a combination. Axes: speed, battery use, and ease of retracting a false alarm. Push only is fast, but a false alarm can damage trust, so the writer currently leans toward the combination. How to test the interface for older users is undecided; the team has no user-testing experience. The decision needed is whether to budget for an outside usability study.

Memo that names the topic and lists questions:

> # Considerations for a local disaster alert app
>
> Smartphone apps have drawn attention as a way to deliver disaster information. This memo considers the potential of a local disaster alert app.
>
> The following points need study:
> - How should notifications work?
> - How can we make the interface easy for older users?
> - How can we encourage use in normal times?
>
> These points require further study.

Memo that states the claim and the leaning:

> # Disaster apps are not opened in emergencies because there is no reason to open them in normal times
>
> The county report found that municipal apps are opened far less often during disasters than their download counts suggest. I believe the cause is that residents have no reason to open the app in normal times. This memo asks for decisions on two points: the notification method and how to test the interface for older users.
>
> The notification options are push only, siren-linked, and a combination of the two. They can be compared on speed, battery use, and how easily a false alarm can be retracted. Push only is fastest, but a false alarm can damage trust. I currently lean toward the combination.
>
> The open question is how to test the interface for older users; the team has no user-testing experience. The decision requested here is whether to budget for an outside usability study.

The second version uses only the supplied report, options, axes, and the writer's own leaning. The cause is stated as the writer's view in both the title and the body. No number, comparison, or proposal is added.
