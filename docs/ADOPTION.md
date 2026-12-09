# Adoption

## Where the technology is

On the course's readiness scale (technically possible → demonstrable → operationally viable → institutionally scalable):

- **LLM text classification in general** is past demonstrable and moving toward operationally viable. Companies already use it to sort support tickets and reviews.
- **ClarityLens itself is demonstrable.** It works end to end on fictional data, and we measured it. It is not operationally viable yet: no real students, no faculty usefulness data, and no approved vendor.

On the hype cycle, AI in education still gets a lot of excitement, and there's a real risk of tools promising more than they show. That's why we report misses, keep a rules comparison, and recommend a small pilot rather than a launch.

## Value

| For | Value |
|---|---|
| Instructors | The top 2–3 things the class is stuck on, within a day, without reading every comment |
| Students | Quieter students get heard, with no grade risk, and they see their feedback lead to a change |
| TAs | Know what to cover in recitation |
| Program | Earlier fixes, which should mean fewer students falling behind. A pilot would need to prove this. |

**Creative destruction, at small scale.** The old way, an end-of-term survey that arrives too late, is replaced by a weekly loop. Faculty time moves from sorting comments to deciding what to reteach.

## Using Rogers' five factors (Week 6) on our own product

| Factor | ClarityLens today | What would help |
|---|---|---|
| Relative advantage | Faster than reading comments by hand, if the labels are right | Pilot data on time saved and usefulness |
| Compatibility | Fits existing exit tickets or reflections | Brightspace integration so there's no new login |
| Complexity | One short form and one page for faculty | Keep it that small |
| Trialability | Runs on a laptop or in a browser with no install | One-course pilot |
| Observability | "You said, we'll revisit" messages make the change visible | Share pilot results with other faculty |

Our first users would be innovators and early adopters: instructors who already run exit tickets. Crossing the chasm to the early majority needs proof that it saves time, simple setup, and clear privacy approval.

## Barriers

- **Privacy and legal approval.** The AI vendor needs an NYU agreement. This is the longest step.
- **Trust.** One wrong theme in week one can lose an instructor. That's why held items and the confidence threshold exist.
- **Participation.** Reflections only help if students write them. The close-the-loop message is our main lever.
- **Cost and ownership.** Someone has to pay for API calls and maintain the prompt and themes. We'll measure cost in the pilot rather than guess.
- **Survey fatigue.** Two minutes is the limit.

## What a real deployment needs

| Area | Needed |
|---|---|
| Technology | Hosted app with NYU login for faculty only, students stay anonymous; an approved LLM; Brightspace link |
| Data | Retention policy (tags deleted at term end), access logs, a proper name-removal tool such as Presidio |
| People | A reviewer for held items (TA or staff), a contact in student support, a short faculty guide |
| Governance | Privacy and FERPA review, vendor contract, written prohibited-use policy, a named owner |

## Path to scale

| Stage | What happens | Gate to move on |
|---|---|---|
| **1. Now: prototype** | Fictional data, measured against a two-person answer key | 80%+ label agreement, all planted themes found, 0 safety leaks |
| **2. Bigger test** | 500+ reflections labeled by people, held out from prompt tuning, more writing styles | Still 80%+, no big gap between writing styles, stable answers when re-run |
| **3. One-course pilot** | 1 volunteer instructor, 1 term, voluntary, privacy-approved | Faculty usefulness 4/5 or better, less time than reading by hand, students keep participating |
| **4. Program pilot** | 5–10 courses in MS Management and Analytics | Cost per course acceptable, reviewers keep up, no privacy incidents |
| **5. School-wide** | Brightspace integration, central support | Program director and IT sign off |

## Our recommendation

**Continue, to a one-course pilot, but not to real students yet.** First finish the two-person labeling, re-run the AI, build a larger held-out test set, and get privacy approval. The prototype shows the idea works technically. Only a pilot can show it helps teaching.
