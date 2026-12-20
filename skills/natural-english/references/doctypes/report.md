# Reports: carry the numbers through to what should happen next

## The question a report answers

A report answers: what is happening, and what should be done next. Collecting and describing data is not the end of the work. Readers care less about a number itself than about what it means for a decision. If the writer stops at description, each reader has to interpret the charts again. A good report lets someone decide what to do from the first few lines.

## Required elements

Use these six in this order:

1. Purpose: who needs this to make what decision?
2. Opening summary: the main message and its supporting points
3. Findings
4. Recommendations for what to do next
5. Limitations of the data
6. Method, detailed enough for a third party to repeat

Method and limitations can be short, but do not drop them. Without method, readers cannot check the numbers; without limitations, the numbers take on a life of their own. Keep the purpose to one sentence at the top, not a separate section.

## Structure

Build the report as a pyramid: a reader can act from the opening alone, and only those checking the evidence read on.

- **Opening.** After the purpose sentence, write the main message in one sentence. If the request names a decision to make, the main message should say how to make it ("Confirm X before deciding Y"), not just report the finding. Follow with two to four numbered support points, each a conclusion sentence with its main number. Make the points non-overlapping.
- **Body.** Give each support point its own section, with the point as the heading. Each section opens with the conclusion, then shows the evidence (table or figures), then a short explanation in prose. Put definitions next to the first table where the number appears, not in a separate definitions section.
- **Comparisons.** Tables are appropriate for segments, hypotheses, or options compared on the same axes. This overrides the general preference for prose when a comparison is what the reader needs.
- **Separate the layers.** Keep facts (what happened), interpretation (what follows), and actions or tests (what to do) visibly distinct. A reader should be able to tell which sentence is which.
- **Recommendations.** Split them into checks the team can run before the decision and options to choose in the meeting. List options in a table with the supporting number, what still needs checking, and the condition for choosing each ("choose A if the test shows X; otherwise B"). Draw options from proposals in the material, from what the test results will decide, and from doing nothing or waiting. Do not invent initiatives or numbers (duration, cost, projected effect). If you, the writer, favor one option, say "I recommend" and limit it to one. If the request is routine monitoring with no decision, do not invent options.
- **Limitations and method** come after recommendations. Put a caveat beside any number that is easy to misread. Move technical detail, such as queries and exclusion rules, to an appendix.
- **Follow-up reports** should explain, right after the opening summary, what changed since the last report, what carries over, and what it overturns. Correct an error in a previous report near the top, not at the end; readers need the correction before they read the conclusion.

## Quality criteria

- The opening summary tells a reader what to do next. A list of numbers whose meaning appears only deep in the body is not a summary.
- Facts and interpretation are distinguished in the prose: "Visits fell 8% (source: analytics, July)" versus "We think the drop came from X." Do not blur company data with analogies from other companies.
- Numbers that are easy to misread carry a caveat next to them: one outlier driving an average, a small denominator making rates unstable, seasonal effects preventing a simple comparison.
- Numbers are translated into meaning. "Retention was 4%" leaves the reader to compute the rest; add "96% did not continue."
- The population is defined beside the first table where the number appears: whether visits include bots, the date range, and any filters. If the definition changed since the last report, comparisons do not hold.
- Segment depth varies. Give changed segments more space and dismiss unchanged ones in a line.

## Common AI failures

- **Stopping at description.** The report ends with "visits declined month over month" and never says what anyone should do.
- **Overreaching beyond the evidence.** Recommending a full reprioritization from one partial metric contradicts the caveats two sections later.
- **Repeating one sentence shape for every segment** ("Channel A was X. Channel B was Y. Channel C was Z."), hiding where the real difference is.
- **Burying caveats at the end**, so only readers who finish learn that one outlier drove the total.
- **Comparing periods without checking the population definition.** A change in what was counted looks like a change in behavior.

## Related principles

- Principle 1 (lead with the conclusion): the opening summary is the conclusion, with numbers.
- Principle 12 (close): do not end on description; say what should happen next, within what the evidence supports.
- Principle 11 (fact and opinion): show sources, distinguish primary from secondary, and mark interpretation.
- Principle 10 (certainty): state limitations and correct past errors openly.
- Principle 7 (proportion): give segments different amounts of space.

## Template (opening and recommendations)

```
# Orchard Market traffic report (June 2026)

This report examines June traffic sources so the July marketing meeting can decide the budget split between search and social.

Correction: the May report said search traffic was flat. Internal visits had been counted by mistake. With them excluded, search traffic fell 5% month over month; this month's "second consecutive decline" uses the corrected figure.

Decide the social budget split after reviewing July purchase rates with the top product excluded.

1. Search traffic fell for a second month (71,200 visits, down 8% from May). It accounts for most of the 3% drop in total visits.
2. Social conversion was 4.6%, which looks like 2.3 times the site average of 2.0%.
3. But 41% of social purchases were one seasonal product. Without it, social conversion was 2.1%, roughly the site average.

(Body: one section per point, with the conclusion as the heading, then the table and explanation.)

## What to do next

Check before the meeting
- Calculate July social conversion with the top product excluded.

Options for the meeting
| Option | Supporting number | Choose it when |
|---|---|---|
| Increase the social budget | 4.6% conversion (2.3× average) | Conversion stays above average without the top product |
| Hold the budget and investigate the search decline first | Search down two months running | Conversion falls to about average without the top product |

## Limitations and method
(Place at the end.)
```

## Example: a report that describes versus one that recommends

Material: June totals of 128,400 visits (down 3% from May); search 71,200 (down 8%, second month of decline); social conversion 4.6% against a 2.0% site average; 41% of social purchases were one top product, and excluding it social conversion was 2.1%. The team wants to decide whether to invest more in social after seeing the number without that product.

Description only:

> June visits were 128,400, down 3% from May. Search traffic was 71,200, down 8%. Social conversion was 4.6%.

Revision that reaches the decision:

> June visits were 128,400, down 3% from May. Search traffic fell for a second month, to 71,200, down 8%. The roughly 6,200-visit drop in search is larger than the roughly 4,000-visit drop in total visits, so other sources grew. Social conversion was 4.6%, or 2.3 times the site average, but one product made up 41% of social purchases. Without it, social conversion was 2.1%, close to the 2.0% average. The team wants to choose whether to increase the social budget after seeing the number without this product.

The revision uses only the supplied numbers. The derived counts (about 6,200 and about 4,000) come from the supplied figures, and the recommendation is stated as the team's stated intention, not as a new decision.
