---
name: natural-english
description: Write and revise work documents in natural, clear, readable English, and remove prose that sounds AI-generated. Use for reports, meeting minutes, internal guides, research memos, proposals, slide outlines, technical articles, PR descriptions, emails, and essays or blog posts. Use when asked to make writing clearer, shorter, more direct, or more natural; when a draft feels stiff, vague, over-polished, generic, or AI-written; when scoring how AI-sounding a document is without rewriting it; or when capturing the user's own style in a profile.
license: MIT
argument-hint: "[write|score] [quick|full|exp(score only)] [target file or request]"
---

# natural-english

Write and revise work in clear, natural English. This covers reports, meeting minutes, internal guides, research memos, proposals, and slide outlines, as well as technical articles, PR descriptions, emails, blog posts, and essays. It also covers removing the habits that make prose read as AI-written.

A script detects suspicious spots mechanically (`scripts/lint.py`). You decide whether to change each one by reading its context. AI models are poor at noticing their own verbal habits, so detection is delegated to a machine.

## The most important rule: do not add content the source does not contain

When revising an existing document, do not add facts, numbers, names, dates, conditions, evaluations, opinions, or policies that are not in the original. A reader takes everything in the revised document as something the author said. An addition, even a correct one, puts words in the author's mouth.

These changes also count as adding:

- Changing the degree of certainty. "We will discuss it again next time" becomes "We agreed." "Might" becomes "will." A definite statement is weakened to a guess.
- Adding the author's experience or view. "This has helped me many times." "I recommend that you..."
- Adding a numerical framing the source does not have. "There are three reasons." "They fall into three main types."
- Rewriting a number or table value. If it looks wrong, leave it and tell the user.
- Adding a paragraph of general caution or background that the source does not contain.

You may add only a gloss that follows directly from the source: the full form of an abbreviation, a short explanation of a term, or a connector that expresses a relationship the source already makes clear. If the relationship is not clear from the source, do not add a connector (section 3).

For example, suppose the source says:

> Sato proposed using inventory turnover, and Suzuki agreed. They will discuss the final decision again next time.

A wrong revision adds a decision, an owner, and a date that were never there:

> They agreed to switch to inventory turnover. Tanaka will draft the proposal by July 18.

A correct revision changes only the wording:

> Sato proposed using inventory turnover, and Suzuki agreed. The decision was carried over to the next meeting.

Two more revisions that preserve the content:

- Source: "By using this tool, it can be said that work efficiency can be greatly improved."
  Revision: "This tool would likely improve work efficiency substantially."
  The cautious inference in "it can be said" stays a cautious inference; it does not become "will improve."
- Source: "This fact shows that the previous assumption was wrong."
  Revision: "This fact shows the previous assumption was wrong."

The same rule applies when writing new text. Use only material the user gave you and facts you can source. If the material is thin, do not fill the gap with guesses; tell the user what is missing.

## Execution modes

Use one of two modes, depending on how much effort the task deserves.

**Quick** is the default for everyday documents. Finish in this conversation without subagents. Read one file from `references/doctypes/` once the document type is clear. Always run lint at least once, even on a short document: noisy detectors stay quiet on a few paragraphs, while banned phrases and overused contrasts can fire on a single sentence, and the run takes seconds. When revising an existing document, write out the paragraph-by-paragraph review that lint prints at the end (section 3) before editing. The structural review (section 5) can be a read-through of the headings and each paragraph's first sentence. Run `calques.py` and, for revisions, `newfacts.py` at the end (section 6); both take seconds. A typical quick pass takes well under a minute.

**Full** is for requests such as "do a thorough pass," documents where errors carry consequences (external, executive, or legal readers), and documents over roughly 5,000 words. Run `outline.py` and `terms.py` as well as lint, and complete the structural and readability checks in section 5. If the environment lets you choose reasoning effort, use high; lower effort tends to skip steps with a plausible excuse.

Use subagents only when splitting a long document across readers saves time. Do not delegate the writing itself: emphasis and connections between sections survive only when one writer sees the whole document. Decide yourself whether to act on each issue a subagent reports.

Tell the user before a full pass that it will take longer. When in doubt, finish with quick and say that a full pass is available.

## Invocation

Interpret a command-style call as follows:

- `/natural-english [quick|full] <target>`: write or revise (default). Decide from the target whether the task is new writing or a revision.
- `/natural-english write [quick|full] <topic or material>`: write new text. Start at section 1.
- `/natural-english score [quick|full|exp] <file>`: diagnose only and do not modify the document. Read `references/diagnose.md` first; the scoring formula and output format live only there. You may offer a rewrite after the diagnosis, but do not rewrite unless asked.

A request to check the argument itself (claims versus evidence, contradictions, premises) is outside this skill. Handle it as a separate logic review rather than a prose edit.

If the user gives no mode, choose by the criteria above. Treat natural-language requests the same way: "Write something about X" is a write task; "Does this sound AI-written?" is a score task.

## 1. Decide before writing

### Reader and purpose

Decide who will read the document and what should happen after they read it. If you cannot tell, ask the user. When the document fits one of these types, read the matching file for required elements and common AI failures:

- Meeting minutes: `references/doctypes/minutes.md`
- Report or analysis: `references/doctypes/report.md`
- Internal guide or manual: `references/doctypes/guide.md`
- Research memo, discussion paper, or proposal: `references/doctypes/memo.md`
- Slide outline: `references/doctypes/slide.md`

### Main message and headings

Before drafting the body, write the main message in one sentence. If you cannot, the material is insufficient (see Material).

A heading should state the section's conclusion, not carry a label such as "Background" or "Summary." Read the headings in order and check that the argument holds before you write the body. If a conclusion is conditional and does not fit in a heading, do not put a stripped-down version there; use a heading that names the topic instead (section 3). Do not force every heading into the same "Noun: conclusion" shape; a row of identical shapes looks mechanical on its own. Short sections may keep a plain label. A heading must not assert more certainty than the body: if the body says "planned," the heading must not say "will happen." Readers often judge from headings alone, so a definite heading overrides a qualification in the body.

### Emphasis and proportion

Give important sections more space and light sections less. If every section has the same depth and the same sentence patterns, readers cannot tell which points matter. Before writing, list the points and decide how much space each deserves.

Proportion is about length, not ranking. Do not impose a "top priority / secondary / later" order on items that are genuinely parallel. Add sequence only when the content already has one.

### Material for new writing

If you have no names, numbers, or concrete examples, the draft will fill up with generalities. If a claim can be explained without a single name, number, or event, the material is thin.

If web search is available, form a provisional claim and evidence, test them with search, and rebuild the claim if the search breaks it. Do this once or twice. If search is unavailable, ask the user whether they have concrete examples, numbers, or primary sources. If they have none, say that the result will stay general and proceed.

### Style profile (optional)

If `style-profile.md` exists at the project root or at a location the user names, read it and follow its notes on viewpoint, vocabulary, and rhythm. If it does not exist, use the general guidance here. Only when the user asks to have their style learned, derive traits from three to five past pieces using `assets/style-profile-template.md`, and write a profile. Describe traits as tendencies, not rules. If the user says they never use a particular word or pairing, or finds it unnatural, record that pairing under "Avoid" with its source and scope. Do not turn one objection into a general ban, and record the pairing, not the whole word.

## 2. Principles for writing

Apply these principles when writing new text. When revising, apply them only to spots you have decided to fix, and only within the content already in the document. Never add content to satisfy a principle. For example, if the source does not say what to do next, do not invent a next step for principle 12. In particular, keep the source's degree of certainty (principle 10) and its separation of fact and opinion (principle 11), and change only how they are expressed. "It is thought that" may become "we estimate," but not "it is certain." When principles conflict, choose the one that does more to help the reader understand.

1. **Lead with the conclusion.** An opening such as "This article discusses..." tells the reader nothing. Put the conclusion in the title or first sentence. In a long document, follow it with a short summary of the conclusion and the main numbers.
2. **State the section's conclusion in its heading** (section 1).
3. **Use prose for causes and sequences.** Bullets erase the "so" and "but" between items and leave the reader to reconstruct them. Use bullets when the items are genuinely independent, such as a list of assignments with owners and dates. If a bullet list reads "inventory fell / an alert fired / the owner missed it / stock ran out," and the source makes clear that the alert fired but was missed, write it as prose: "Inventory fell and an alert fired, but the owner missed it and stock ran out." If that relationship is not in the source, do not add it.
4. **Explain a technical term before naming it.** Readers remember a name better once they can attach it to something they already know. At first use, a short comma-free gloss in parentheses may be enough; if the explanation needs commas, write it as a sentence instead of a parenthetical. Use the name that readers in that field use when they write. Do not replace a mechanism or object with a short invented metaphor: do not call a public endpoint "the front door," a request "an ask," or an overnight batch job "the nightly worker." Use verbs that say what happens rather than "fires," "picks up," or "resonates." This substitution is most tempting in short spaces such as diagram boxes and table columns. Internal working names from the source (experiment labels, branch names, segment names) are unknown to readers; say what they refer to instead of repeating them. Avoid teaching readers a new label for the document ("hereafter, 'Tier A'"); say the thing in words, or coin a name whose meaning is clear by itself (call a proposal that puts address and payment on one screen "the single-screen proposal").
5. **Support abstract claims with names, numbers, and examples.** When you lack material, do not fill the gap with a guess. State what would have to be checked and leave it open.
6. **Use bold only for the few points that truly need to stand out.** Bolding something in every paragraph means nothing stands out. Do not decorate work documents with emoji or symbols; they add no information and pull the eye away.
7. **Vary depth with importance** (section 1).
8. **Do not repeat the same pattern three times.** If three definitions, three section structures, or three sentence openings share a shape, change at least one. The first structure chosen is easy to repeat, so this habit survives to the end. Change it to fit the content: reorder a clause, change the subject, or merge two sentences. Do not insert a rhetorical question or a fragment just to break the pattern.
9. **Use negation only where the reader plausibly holds the wrong belief or the facts require the distinction.** "Not X but Y," "This is not X. It is Y," and "not necessarily" draw attention to the construction rather than the content when used for emphasis. GPT-family models in particular write sentences that head off objections nobody raised (section 3).
10. **Express certainty in the wording, not with vague endings.** State what can be asserted. Mark estimates as estimates and unverified items as [VERIFY]. Sprinkling "it seems" and "may" across a document leaves readers unable to tell what is known from what is guessed.
11. **Separate fact from opinion.** Give facts a source or data; mark opinions as the writer's ("I think," "we estimate"). Both can end in a period, so the ending alone does not distinguish them. Do not present a fact you cannot source as a fact.
12. **Do not repeat the body's summary in the close.** Compress the key point into one or two sentences. In a report, say what should happen next. Take the next step from the source material or the user's thinking. If you derive a recommendation yourself, mark it as a recommendation ("I recommend..."), and do not recommend beyond what the evidence supports. Guides and minutes may need no closing paragraph at all because they already have a next action elsewhere.

Sentence-level conventions:

- Keep the register consistent: not too casual, not inflated. Contractions and plain verbs are fine when the publication allows them; do not mix contracted and uncontracted forms randomly.
- One main claim per sentence. Aim for about 15–25 words, but do not cut a sentence just because it is long when the length comes from naming the actor or making a relationship clear. Lint's `--reading-load` flags sentences over 35 words by default.
- Put long modifiers before short ones, or move the long one after the noun. Keep subject and verb close.
- Use parentheses only for short, comma-free material: an abbreviation's full form, a brief gloss, an issue or commit number. If the aside needs a comma or a sentence, write it in the body or as its own sentence. Parenthetical content is easy to skip, and important facts put there get missed.

Adapt these principles by genre. Technical writing enforces one idea per sentence and consistent terminology most strictly. Business writing prioritizes the conclusion-first structure. Essays may deliberately delay the conclusion, leave ambiguity, or use fragments; treat those as the writer's choices. Public-facing or general-audience text should use shorter sentences, plain words, and explicit subjects, and avoid double negatives.

## 3. Revising an existing document

Do not decide how to revise based on whether a human or an AI wrote the document. It is hard to tell from prose, and drafts from newer models trigger fewer lint findings. Instead sort each possible change into one of three groups: fix always, fix only with a reason, never.

### Fix always

- **Performance and hype words.** Delete them to remove them (see below).
- **Wording that lint flags and context confirms.** Each finding includes a repair hint.
- **Unnecessary negation** (see below).
- **Places that make the reader work.** These six can be fixed without adding content:
  - *Wordy phrasing* that adds length and no information: "We are planning to move forward with the implementation of X" becomes "We plan to implement X."
  - *Sentences carrying two or more claims.* Split them by claim.
  - *Lists or paragraphs whose frame arrives late.* A list followed by "These are the points we checked" should start with "We checked these points." Use the source's own words.
  - *Parentheses stuffed with content:* a sentence inside parentheses, a list inside parentheses, or a naming convention inside parentheses ("we call this X"). Move the words into the sentence before the parentheses. A list or explanation should modify the noun it was attached to, and the person who acted should be the subject. "We need to confirm two points (shipping cost, return window)" becomes "We need to confirm the shipping cost and the return window." "We booked a meeting room (Kimura in General Affairs arranged it; use is free)" becomes "Kimura in General Affairs booked a meeting room. Use is free." Use a separate sentence only when the content cannot fit into the first one. That sentence should share the previous sentence's subject and read as a continuation, with a matching sentence shape. "I wrote the migration guide (#512; it has not been reviewed yet)" becomes "I wrote the migration guide in #512. It has not been reviewed yet." Do not use a "The target is..." or "Examples include..." sentence that picks the noun back up; it reads more choppily than the parentheses did. Do not add connectors or relationship words ("because of this," "a point raised by...") that the source does not support. Keep short comma-free parentheses and parentheses holding numbers or sources that support a claim ("search traffic fell (71,200 visits, down 8% month over month)") because they are the author's style. Keep an essay's parenthetical asides as part of its voice.
  - *Vague headings* such as "About X" or "Considerations." Use words from the body to say what the section covers. Do not give every heading the same shape.
  - *Key terms used without explanation.* Add a short gloss at first use, drawn only from the source: "SLA (an agreement on the quality of service)."
- **Phrasing the reader cannot pin down** (see below).

Lint barely catches the reader-effort items. A straight read-through will conclude "it already reads fine" and miss them, so check them paragraph by paragraph. Lint prints a "Paragraph-by-paragraph review" list at the end of its text output, numbering headings, each bullet, each table row, and each prose paragraph with line numbers. For every item, write out anything matching the six categories above or the unclear-phrasing types below in the form "N: phrase → what it refers to." If nothing matches, write "N: none." Do not start editing until you have written an entry for the last item. Do not skip this in quick mode. Fix what you listed, and record each item the same way as a lint finding: fixed, or kept with a reason (section 4). `python3 scripts/paragraphs.py <file>` prints the same list.

When revising headings or an opening summary, do not drop conditions from the body. A conclusion without its condition is stronger than the original. If the body says "annual-plan customers who make more than 100 requests a month get the discount," do not write "heavy users get the discount" at the top. Include the condition in the summary and split it into two sentences if it gets long. Headings must stay short, so put only an unconditional conclusion in the heading; when conditions are complicated, use a topic heading such as "Discount eligibility."

Do not replace clear words just because you prefer others. "Try it easily" does not need to become "trial it conveniently"; "let us know" does not need to become "notify us." Swaps that leave the reader's understanding unchanged are noise. Unclear phrasing, described next, should be fixed even when lint does not flag it.

### Put unclear phrasing back into ordinary words

AI prose blurs content with metaphors and loose substitutes. The writer usually has the exact thing in mind but encodes it as a soft phrase; the reader then has to reconstruct it. The model that wrote it finds the phrase natural, so a read-through does not catch it. It is especially common where prose explains what code does, as in technical articles and PR descriptions.

To find it, go paragraph by paragraph, look at every verb and noun, and ask: *can I name the concrete thing in the facts and names of the source or the code?* If yes, but the text uses a broader phrase, it falls into one of these types:

1. **Image without content.** A metaphor stands in for what happens, and the reader stops at "what exactly does that mean?" ("This change shifts the team's center of gravity.") Treat any phrase whose meaning cannot be recovered the same way.
2. **A new name for something already named.** Code behavior, a column or state, or a term used earlier in the same document is renamed with a word that has no single reading. "Unpaid orders float in limbo" could mean they stay pending or that nothing references them anymore. Do not rename an established thing midway; readers take the new name for a different thing.
3. **Anthropomorphism.** Files, data, markets, and systems are described as people or living things ("the config grows," "the data tells us," "the market rewards").
4. **Borrowed metaphors and idioms with no plain equivalent in context.** "Low-hanging fruit," "move the needle," "north star," "guardrails," "circle back," "deep dive," "table stakes," "double-click on," and "surface" when it means "raise" all get their meaning from another setting. Even when the audience knows them, they hide what actually happens. Use an ordinary description if the source gives one.
5. **Mismatched word combinations.** A verb that does not normally go with its object ("terminate the deadline," "step on the risk"), or a plain verb swapped for a stiff one ("utilize" for "use," "commence" for "start," "facilitate" for "help"). Check the reverse too: a technical term replaced with a folksy word that the field does not use.
6. **Developer or internal slang carried into formal prose.** "The server dies," "throw it on the queue," "the logs spew," "the process blows up." These work in conversation but blur what happens in a document. Write the event: exits, returns an error, enqueues, writes.
7. **Nominalizations that hide the actor.** "Handling of duplicate registrations" does not say who fixes what. Write "fix this so the same user cannot register twice." "The implementation of the new process will take..." becomes "The team will implement..." if the source names the actor.

Types 2, 4, 5, and 7 look natural to both the writer and a revisiting model, so an impression is not enough. Check by hand:

- **Say it plainly.** Replace the phrase with a sentence that names who does what to what, using only facts from the source. "Unpaid orders float in limbo" might be "Unpaid orders stay pending" if that is what the source says. "The config grows" becomes "The config file gains fields."
- **Turn noun phrases back into verbs.** For "The handling of X," ask who handles X and how. If the verb sentence says what happens more clearly, it is type 7. "Tidy-up of permissions has not started" can become "We have not decided who gets which permissions."
- **Check the word combination against ordinary speech.** If no one says "terminate the deadline" in conversation, do not write it in a report. Prefer the plain verb unless it is the field's established term.
- **Compare with how the reader's field writes.** A public endpoint is not "the front door," a request is not "an ask," and a retry is not "a pickup." If the reader would write a different name in a design doc or ticket, use that name. `calques.py` (section 6) lists candidates.

Do not change idioms that create a concrete image and are used in ordinary work writing ("keep an eye on," "take a step back" only if literal, "get up to speed"). Do not change established idioms, quotations of a speaker, or field terms with one fixed meaning ("the cache is hot"). Whether a term is established depends on written usage in specifications and reference material, not on engineering conversation alone. Fix the same word where its meaning is not fixed. Do not change a metaphor whose meaning is spelled out in the same sentence ("We back up the database every night, so the data is protected"). One odd phrase per paragraph is easy to skip; several make the reader ask "what does this mean?" over and over, so review all of them in the paragraph together.

Repair rules:

- Write the content of the metaphor in ordinary words drawn from the source. "The config grows" becomes "The config file gains fields"; "pick the low-hanging fruit" becomes "start with what can be done now."
- Use existing names for existing things. For code behavior, say what is selected, which column receives what, and what is not run. Return to the ordinary name used in the material or code.
- Preserve connotation (direction and strength) and breadth of meaning. Preserve sentence type (fact, opinion, proposal, hypothesis, report) and certainty.
- Do not replace a loose phrase with stiff jargon. "Grows" does not need to become "is expanded."
- An AI-written metaphor may have no content even for its author. If context leaves one reading, use it and report the reading in your reply: "'shifts the team's center of gravity' was read as 'changes who owns which area,' based on the ownership table; if you meant changing priorities, the wording should say that." The user can then choose another reading.
- If context does not settle the reading (two or more readings fit equally), do not change it. List the readings and ask the user.

### Keep only negation that carries content

Negation falls into three kinds, handled differently. Lint's `antithesis_repetition` detector flags overuse.

- **Heading off an objection nobody raised.** Often "just because you do X does not mean Y" ("Adding CI does not automatically eliminate bugs."). The actual point usually comes in the next sentence, so delete the whole sentence. If deleting it breaks the connection to the next sentence, keep it.
- **Negate, then restate: "A is not B. It is C."** Remove the negation and attach the subject to the positive sentence. Do not add new words. "Code review is not a place to hunt for mistakes. It is a chance to share design intent." becomes "Code review is a chance to share design intent."
- **Negation with content.** It narrows an ambiguous word ("Here, 'light' means startup time, not file size"), states a fact readers commonly get wrong ("SQLite is not a database server running in a separate process"), or gives a necessary caution ("Putting a secret in an environment variable does not protect it."). Keep these. Keep contrasts that explain a difference ("It resends only the changed part rather than the whole file") because removing them breaks the explanation.

### Remove performance language by deleting it

AI prose often adds words that raise the volume without adding content: exaggeration ("thoroughly," "without exception," "dramatically"), dramatized physical reactions ("the warning bell kept ringing in my head," "a chill ran down my spine"), and direct address to the reader ("Have you ever experienced this?").

Delete such words only when the sentence still says the same thing. Do not replace them with another intensifier. "An overwhelming number of users" becomes "many users," not "a very large number of users"; a substitute usually smuggles in another performance. After deleting, check that the sentence is still grammatical; if it is not, leave it alone. "That is nothing other than an abandonment of X" breaks when "nothing other than" is removed. A sentence that contains only emotion and no fact ("...a chill ran down my spine.") can be deleted whole.

- Good: "This guide thoroughly explains how to edit the config file." → "This guide explains how to edit the config file." (delete "thoroughly")
- Good: "Projects without tests are without exception harder to maintain." → "Projects without tests are harder to maintain." (delete "without exception")
- Bad: "'Which settings are in use?' and 'Where do I change them?' are completely unknowable." → "Which settings are in use? Where do I change them? There is no clue." The revision splits the question into fragments and adds a closer that was not in the source, creating new performance instead of removing it.

When the user has shown that an essay's voice is intentional, skip this fix.

### Fix only with a reason

Structural changes such as swapping bullets and prose, rearranging paragraphs, or changing the number or order of headings are allowed only when the user asks for them, or when you can state concretely that a reader would otherwise misread or fail to find something. Applying one transformation to every item erases the natural unevenness of the original and makes the result look more mechanical. In a blind evaluation, the revision that turned every heading into a conclusion passed the original on reader value but lost on whether it looked human-written; the same kind of trade applies here.

- Before restructuring, list the original headings and sections and label each keep or change. Default to keep. If changes exceed 30% of the total, record why (section 4).
- Rewrite at most two or three headings as conclusions, where the reader would otherwise have to open the section to find out what it says.
- Convert a bullet list to prose only where a causal or chronological link is hidden. Keep action-item lists and advice lists that readers will scan for a particular entry.
- Do not turn consecutive lines into bullets unless asked.

When splitting a sentence, reuse the original words. Do not add a connector between the new sentences ("However," "That said," "As a result," "So," "Therefore") that was not in the source. Connectors already in the original ("but," "because," "so") may stay.

### Never do these

- **Add content the source lacks** (the opening rule). This includes the author's opinions or plans, turning "undecided" into a decision, and adding empty transitions ("Below, we look at each point"). A sentence in the source's own words that frames what comes next does not count as an addition.
- **Add a new summary section** ("Key points," "Summary") that the source does not have. Leave the conclusion where the source put it. If you think moving it to the top would help, propose that to the user. The one-sentence frame before a list, allowed above, is not this.
- **Supply a missing subject.** In minutes especially, guessing who spoke or acted creates a false record. Point out unclear attribution to the user instead.
- **Change numbers.** If the source's numbers conflict ("the following three points" followed by four items), do not fix them silently; tell the user.
- **Add examples or numbers to a paragraph that stays general.** Tell the user what material would make it concrete.
- **Delete claims, examples, evidence, exceptions, or conditions.** Delete only repetition that adds no information. A sentence with a new implication (a condition or consequence) is not repetition even if it looks similar. When in doubt, keep it.
- **Fill a missing required element of a document type with boilerplate.** Decide whether the document really needs it; if it does, write it from the source's content. If the content is absent, ask the user.
- **Flatten the author's quirks.** Quotations in the speaker's voice, contractions, level of formality, deliberate emoji or emoticons, arrows and abbreviations, spelling choices, line breaks used for structure (do not join them into one paragraph), and uneven section lengths are the author's trace. Keep them unless they block comprehension. Flattening them produces a document nobody can attribute to a writer.

## 4. Mechanical detection with lint

```
python3 scripts/lint.py --json <file>
```

The linter reports:

- `forbidden_phrase`: stock phrases in five groups, with different severities. Clichés and meta-commentary are critical; buzzwords and hedges are warnings; filler and wordy stock phrases are informational.
- `antithesis_repetition`: negation-then-affirmation contrasts used at least three times and in at least 3% of sentences. All instances are reported together.
- `transition_overuse`: sentences opening with "However," "Moreover," "Furthermore," "Additionally," and similar connectors, when they reach the genre's ratio. All instances are reported together.
- `template_heading`: generic headings such as "Introduction," "Overview," "Key Takeaways," or "Conclusion."
- `bold_overuse`: too many bold spans for the document's length.
- `emoji`: emoji or pictograph symbols in the text.
- `em_dash_overuse`: many em dashes or spaced en dashes for the document's length.
- `low_burstiness`: sentence lengths vary too little (at least ten sentences).
- With `--experimental`: `low_specificity` (long paragraphs with no numbers, names, or quotations and several abstract terms) and `repeated_sentence_lead` (three or more sentences opening with the same three words). These are less reliable; use them as prompts for reading, not verdicts.

If you know the genre, add `--genre essay|tech|business` to use genre-specific thresholds and reduce false positives. The profiles change the long-sentence threshold, the minimum sentence-length variation, and the limits for bold, em dashes, and transitions.

A lint finding is a suspicion, not an order to change everything. Each finding's Detail says what it saw, and Fix says how to repair it. Decide in context whether to fix or keep it. When unsure, read the sentence aloud and ask whether a person would say it that way.

Record each finding as fixed, or kept with a one-phrase reason: "part of a product name," "needed for the contrast," "established technical term," "natural in this genre," and so on. "Kept" without a reason means the judgment was skipped. The `low_burstiness` finding is advisory: do not add terse punchy sentences to satisfy it (principle 8). A record in your reply is enough; if the user wants a file, follow section 7.

```
- [fixed] forbidden_phrase "leverage": replaced with "use"
- [kept/product name] forbidden_phrase "Robust": part of the product name "Robust Backup"
```

Where Python is not available (for example, in a browser chat), use `references/manual-checklist.md` to check the same categories by eye.

## 5. Review structure and readability

Lint sees the surface of sentences. A bullet-heavy set of minutes or slide outline can produce almost no findings, so review structure separately.

### Structural review

Read only the headings and the first sentence of each paragraph, in order, and check:

1. Does the argument hold from the headings and first sentences alone?
2. Does each heading state a conclusion?
3. Do the same shapes repeat: definitions, section structures, sentence openings?
4. Is depth varied from section to section?
5. Does the reader wait too long for the conclusion? Is the reader made to follow a reveal plot ("assumption → anomaly → explanation → payoff")? Incident reports where the sequence is itself evidence, and essays about a discovery, may keep chronological order.
6. Does the close point to what should happen next? Check this for new reports. When revising, check it only if the source already says what comes next.

`python3 scripts/outline.py <file>` extracts headings, each paragraph's first sentence, and bullet groups with line numbers. If the document type is known, also check the required elements and common failures in its doctype file.

### Readability review

`python3 scripts/lint.py --reading-load <file>` flags long sentences, parenthetical asides, double negatives, list-like sentences with many commas, and long paragraphs. This is a separate check: it does not affect the naturalness score, and it has no `--baseline` comparison. Fix a flagged sentence when it makes the reader work (section 3).

Check in this order. Items 1–8 put the most load on the reader first; item 9 only shows up across the whole document, so review it with the structural checks above.

1. **Nested negation and conditions.** Rewrite double negatives and stacked conditions plainly. After rewriting, verify that truth conditions match the original. "Unless the setting is disabled" and "if the setting is enabled" differ when the setting is absent. If the author avoids a claim on purpose and the meaning cannot survive intact, leave it.
2. **Distance between dependent parts.** Split a sentence that carries two or more claims. Check whether subject and verb drift apart, and whether a long modifier should come later. Place commas at structural breaks. A chain of "which ... which ..." clauses usually needs splitting. Make sure "this" and "it" have one clear referent in the previous sentence.
3. **Weight of words.** Replace abstract nominalizations with verbs so the actor and action are visible. If passive constructions hide who acted and the source names the actor, name them; never guess. Replace jargon that different readers read differently ("agenda," "commit," "align," "surface") with plain words, unless the audience uses the term precisely. Everyday technical words ("version," "copy," "file," "update") stay.
4. **Wordy phrasing.** "Has the ability to" becomes "can"; "in the form of" becomes "as"; "in order to" becomes "to." These add length without information, so delete or shorten; do not add.
5. **Paragraphs.** A wall of text with no breaks hides where to pause; a string of one-sentence paragraphs cuts the logic. Avoid both. Let paragraphs follow topics.
6. **Lists buried in a sentence.** Open a sentence into bullets only when it contains three or more parallel items and has become hard to scan. Do not format every item as a bold label; that pattern is itself a hallmark of AI-written documents.
7. **Repetition across paragraphs.** If a paragraph restates an earlier point, delete only the part that adds no information (section 3).
8. **Inconsistent names.** Call the same thing by the same name. `python3 scripts/terms.py <file>` lists acronyms and capitalized terms by first occurrence with a gloss hint.
9. **Structure and reader knowledge.** Fix a conclusion that stays hidden until the end, and terms used without explanation.

Shorter is not the goal by itself. First check that the necessary facts remain and that subject and verb, modifier and modified word still match. Choose the shorter version only between candidates that pass those checks. Splitting a sentence or opening a list legitimately increases the word count.

## 6. Converge and finish

After applying fixes, run lint again. Pass the previous `--json` output to `--baseline` and the script marks each finding resolved, new, or persisting; only new and persisting remain to review. The pass is converged when every finding is either fixed or kept with a reason, and fixing one thing has not created fresh findings. Do not fix a number of rounds; stop when this state is reached.

If the same finding recurs twice in a row, rewording is not converging. Rewrite the sentence or paragraph structure, or keep it with a reason.

Once converged, compare the revised document with the original and check for facts, numbers, evaluations, or policies that are not in the source (the opening rule). For new text, check for facts missing from the material. New text also falls into vague phrasing that feels natural to the model: sentences with an abstract noun as subject and no content ("Three themes emerge"). Use the paragraph-by-paragraph method from section 3, even on new text, and fix those spots. Apply the same check to your reply and report to the user. Replies never go through lint, so nominalizations copied from the style of the draft ("the checking of the text," "the matching of findings") survive there. Use ordinary verbs or established nouns ("check," "comparison") instead.

### Match the reader's vocabulary

Phrases such as calling a public endpoint "the front door," a request "an ask," or a token "working" can escape the writer's own review: the writer knows the intended meaning and reads it back. Detection has to happen mechanically because fresh wording creeps in on every rewrite, including a full restructure.

1. Run `python3 scripts/calques.py <file>`. It lists candidates for business metaphors, system anthropomorphism, nominalizations, and weak verb-plus-noun phrases, including text in headings, tables, and bullet points. It does not judge, so it also lists false positives.
2. For each candidate, decide in context. Is this the name the reader would write themselves? If not, replace it with the reader's name. Does the verb alone say what happens? If not, state the event. "The token works" should say "the endpoint accepts the token" if that is what the code does. Keep accurate descriptions such as "the endpoint that issues tokens."

### Find facts that exist only in the revision

For an existing document, list numbers, dates, and names that appear only in the revision. Compare with the original when it still exists as a separate file. If you edited a git-tracked file in place, `--git` compares it with the last commit. If neither applies, copy the original to a scratch directory before editing (section 7).

```
python3 scripts/newfacts.py <original.md> <revised.md>
python3 scripts/newfacts.py --git <revised.md>
```

Delete any listed item that is a fact absent from the original, or restore the original content. Keep a gloss that follows directly from the original, such as the full form of an abbreviation. The script detects only new numbers, dates, and proper names. It cannot detect details added with ordinary nouns, a change in certainty, or swapped speakers, and it skips a single capitalized word at the start of a sentence because that is usually an ordinary noun. Even an empty output does not replace your own check.

## 7. Clean up

Do not leave intermediate files from the pass in the document's directory: lint JSON, records of decisions, copies of the original, partial drafts. Put them in the environment's scratch space, or a temporary directory made with `mktemp -d`. Delete the temporary directory when the task is finished. The only files that belong in the user's project are the finished document and, if the user explicitly asked for it, `style-profile.md`.
