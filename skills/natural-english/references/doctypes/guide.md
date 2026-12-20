# Internal guides: written for lookup, not for reading cover to cover

## The question a guide answers

A guide answers: "What do I need to do, and what are the rules?" Readers come to it with a task, look for the section that matches, and leave. They do not read it in order. Design the page so each section works alone.

## Required elements

- Audience and scope, in a sentence or two
- A short "remember first" list, three or four points at most
- One section per topic, task, rule, or exception
- Numbered steps, one action per step
- Rules, deadlines, and conditions as bullets or tables
- Troubleshooting as a symptom → fix table
- Contacts and last-updated date

When writing a guide, two rules from `SKILL.md` give way to how guides are used:

- **Headings name the topic, not a conclusion.** "When the VPN will not connect" works; a sentence-length heading gets skipped in a reference document. Lookup sections may put the answer in the heading ("Lost receipt → file a missing-receipt form").
- **Bullets and steps replace prose.** Readers scan; connected paragraphs hide the line they need. Use prose only for a brief welcome or a short reason that does not fit a line.

## Structure

Use the layout that matches each chapter rather than one shape for the whole guide:

- **Narrative**: for a first-time task, in the order the reader will do it
- **Lookup**: symptom or goal → action, close to a table
- **Hands-on**: one action per step, with a short reason right after the step that needs it
- **Reference**: rows of settings, limits, or fields, described in a table

For any layout:

1. Open with one line addressed to the reader ("If you work from home, connect through the VPN before opening company systems"). A one-line welcome for new joiners is fine. Leave out who prepared the guide and why.
2. Follow with three or four "remember first" points, numbered. More than that will not be remembered. Then point to the most likely starting section.
3. Give each task, rule, or exception its own subheading. Do not gather several into one section of prose. Put the content in steps, bullets, or a table; do not put an introductory paragraph and a rationale paragraph around each one. A reason belongs in a comma-free parenthesis at the end of the line, or one sentence on the next line.
4. Number steps and write one action per step. State what the steps accomplish before listing them. Keep reasons to one short line; move longer explanations to a separate section rather than interrupting the steps.
5. Put rules (deadlines, conditions, exceptions) in bullets.
6. Use everyday words. "The section" beats "the applicable section"; "when this happens" beats "in the event that".
7. Use a two-column table for troubleshooting (Symptom | Fix), for contacts (Problem | Contact), and for terms (Term | Meaning). Readers search by symptom and need the fix on the same row.
8. Check that instructions are addressed to the reader. Do not mix the writer's tasks into an instruction: "Share it at the all-hands and refer to it when unsure" gives one sentence two subjects. Write "Refer to it when unsure" if that is what the reader should do.

Move detailed background to a "Notes" section at the end of a chapter. Do not introduce every note with the same stock phrase; say what the note covers.

## Quality criteria

- The table of contents alone lets a reader find the right section. "Overview" and "How to use" are not topics; "Connecting to the VPN from home" is.
- A reader who skipped earlier chapters can complete the task from this section alone. Do not write bridges such as "Now that you have done X, next we will do Y"; they lengthen the section without helping lookup. A short link is enough for the rare narrative tutorial.
- When a concept appears in several chapters, later chapters state only the difference.
- Do not fill a chapter you cannot write with a section of placeholder prose. "Not yet written; ask X" is better.
- State forbidden actions with their consequence: not "Be careful" but "Deleting the folder removes all saved filters for everyone."
- Write unverified behavior as unverified: "the screen is expected to show X," not "the screen shows X." Do not assert more than the material or the user confirmed.

## Common AI failures

- **Every chapter built to the same template and depth.** A two-line rule and a ten-step setup get the same heading hierarchy and sub-sections. Decide how much each deserves before writing (`SKILL.md` section 1).
- **Boilerplate bridges in every chapter** ("In the next section, we will explain..."). They look like transitions but connect nothing.
- **Asserting unverified UI flows.** A step nobody tested is written as fact. Mark the uncertainty or ask.

## Related principles

- Principle 2 (headings): guides use descriptive headings, not conclusion headings; lookup sections may put the answer in the heading.
- Principle 3 (prose versus lists): guides favor steps and bullets, because readers scan.
- Principle 7 (proportion): keep lookup content light and reference tables compact.
- Principle 8 (no repeated shapes): check chapter openings, note introductions, and cross-references for three identical shapes.
- Principle 10 (certainty): label unverified steps and unwritten chapters.

## Template: a single guide

```
# VPN connection guide (for remote work)

If you work from home, connect through the VPN before opening company systems.

## Remember first
1. Open the VPN app and select Connect before using company systems.
2. Passwords expire every 90 days. You get an email 7 days before.
3. If you cannot connect, see "When it will not connect" below.

First-time setup is all you need for day one. Other sections are there when you need them.

## First connection
1. Download the VPN app from the company portal.
2. Open the app and enter your employee ID and password.
3. Enter the verification code sent to your phone.

## Updating your password
- New password required every 90 days.
- Reminder email 7 days before expiry.
- After expiry, connections fail (IT must reissue the account).

## When it will not connect
| Symptom | Fix |
|---|---|
| "Authentication failed" | Check whether your password has expired. |
| Connects, then drops | Restart your home router and connect again. |
| No verification code | Contact IT. |

## Contacts
| Problem | Contact |
|---|---|
| Connection help | IT help desk (#it-help) |
| Remote-work approval | People Operations |

Last updated: April 1, 2026
```

## Example: turning a paragraph into a lookup section

Material: file one expense claim per receipt; Finance matches claims to receipts individually, so a combined claim is sent back; reimbursement is automatic after approval, usually within 3 business days; at month-end it can run late, and Finance is still checking how late.

Hidden heading, prose:

> ## Overview
> This section explains the expense system. File one claim per receipt. Finance matches claims to receipts one by one, so a combined claim will be sent back. After approval, payment is automatic.

Lookup heading, bullets:

> ## Filing a claim
> - File one claim per receipt. A combined claim is sent back (Finance matches receipts one by one).
>
> ## Reimbursement
> - Automatic after approval, usually within 3 business days.
> - Can run late at month-end. How late is still being checked with Finance [VERIFY].

Both use the same material. The second lets a reader find the section and finish with one bullet.

## Example: a lookup section

Material: if a receipt is lost, file a missing-receipt form instead; the reason a claim was sent back is at the end of the notification email; foreign-currency receipts from overseas travel are converted automatically at the system rate on the filing date.

```
## Lost receipt → file a missing-receipt form instead
## Claim sent back → the reason is at the end of the notification email
## Foreign-currency receipt → converted automatically at the filing-date system rate
```

Each line stands alone. The reader picks the line that matches their situation, so the lines do not need to connect.

## Guides change while they are used

A guide is not a record of a moment; it should change what a reader does now. Put the last-updated date at the end and tell readers where to report a gap. On revision, give more space to the chapters that collect questions and leave quiet chapters alone. Rewriting every chapter on every pass hides what changed.
