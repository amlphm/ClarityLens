# Governance and responsible use

The biggest risk is that ClarityLens turns into a way to watch students. We designed it so that's hard to do technically, not just against the rules.

## What students are told

Shown above the form, in plain words:

> No name, no login, no grade. Your words are read once, then deleted. Your teacher only sees totals, and only when 3 or more people say the same thing.

After sending, each student gets a privacy receipt showing what was kept (week, objective, tag) and that their words were deleted. Students who need personal help are pointed to NYU's Wellness Exchange, which is separate and never linked to the reflection. Participation is voluntary.

## Risks and controls

| Risk | Area | Control in the prototype | Still needed for a pilot |
|---|---|---|---|
| Faculty identify a student from their answer | Privacy | No login, details removed, words deleted after tagging, no individual view or export, 3-mention rule | Real one-submission-per-person without storing identity |
| Student data sent to an outside AI company | Privacy, security | Only de-identified text is sent. Web search off. We ask the service not to store it. Prompt attacks, help requests and anything with a name or ID never go to the AI. | NYU-approved vendor with a FERPA-aware contract and no training on our data |
| The AI mislabels or invents a theme | Reliability | Fixed list of themes, a strict JSON schema, a check on every answer, anything under 70% confidence goes to a person, instructor makes the final call | Larger human-labeled test set; check the AI gives the same answer twice |
| Students who write in simpler or non-native English get misread | Bias | Hard cases include simpler English; accuracy reported separately | Many more examples from real writing styles before any fairness claim |
| Used for grading or an "at-risk" list | Appropriate use | No screen or export shows one student. The data can't support it. | Written policy that prohibits it, and audits |
| The AI guesses who is struggling emotionally | Ethics | It never interprets feelings. Help requests go straight to a person, with the Wellness Exchange number. | Agreed process with student support services |
| Prompt attack or manipulated results | Security | Reflection treated as data only. Known attack patterns are caught before the AI. The schema blocks any extra output. | Ongoing testing with new attack wording |
| Data kept too long | Retention | Words are never stored. Tags live in memory and disappear when the app stops. | Delete tags at term end, keep only class totals |
| Faculty over-trust the numbers | Human oversight | Labels say "reflections, not students." Every theme needs a click before it reaches the plan. Held items are visible. | Short faculty guide on reading the dashboard |

## Prohibited uses

ClarityLens must not be used to grade, rank, identify, discipline or flag individual students, to predict who will fail, or to judge an instructor's performance. It isn't an emergency or support channel.

## FERPA-aware assumptions

- Reflections tied to a course could count as education records once identity can be linked. We avoid that link: no login and no stored text.
- Before any real use, NYU's privacy, IT security and legal offices would review the data flow and the AI vendor contract.
- The prototype uses only fictional data and can't be used with real students as built.

## Who is accountable

| Decision | Owner |
|---|---|
| What to change in class | The instructor |
| Approving a pilot | The program director, with IT, privacy and legal sign-off |
| Reviewing held items | A trained reviewer (a TA or staff member), never the AI |
| Responding to help requests | Student support services |
| Keeping the system accurate and safe | The project team during the pilot |
