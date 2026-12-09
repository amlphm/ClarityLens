# What we proposed vs. what we built

Our October proposal said tool choices could change. Here is every change and the reason for it.

## Kept as proposed

| Proposal | Where it is |
|---|---|
| 2-minute anonymous reflection after class | Student view |
| Course context: weekly topics and objectives given to the LLM | `data/course_context.json`, sent with every reflection |
| LLM returns topic, signal, pacing and confidence in JSON | `engine.py` plus a JSON schema |
| Signals: understood / confused / can't apply | Same, plus "unclear" and "off topic" so the system can say it doesn't know |
| Personal details removed before the AI | `redact()` runs first |
| Low-confidence and sensitive items go to a person | Review queue |
| Theme shown only at 3+ mentions | `aggregate()`, also applied to percentages and pacing |
| Faculty see class-level results and decide | Faculty view: add to plan or skip |
| "You said, we'll revisit X" shared with students | Close-the-loop message |
| Question 1: % confused per objective | The lens and percentage for each objective |
| Question 2: most frequent confusion themes | "What to revisit next class" |
| Question 3: topics still confusing across weeks | "Still stuck across weeks" |
| Extra metric: application difficulty rate | "% understand it but can't apply it yet" under each lens |
| 120 fictional reflections, 20 students × 6 weeks, about 60/20/20 | Exactly 72/24/24 |
| Two team members label independently, then agree | `labeling_sheet.csv` and `check_labels.py` |
| Compare accuracy on non-native English | Reported, with the warning that 3 examples are too few |

## Changed

| We proposed | We built | Why |
|---|---|---|
| Streamlit | Plain Python server with an HTML and JavaScript interface | No installs, runs on any laptop, and the same interface works as a free browser demo on GitHub Pages. It also gave us full control of the design. |
| Claude or GPT | An OpenAI GPT model through Perplexity's API | Our team had Perplexity credit. Swapping models only takes a config change (`.env`). A direct OpenAI connection is included but only tested with simulated responses. |
| Microsoft Presidio for removing details | Pattern matching for emails, phone numbers, student IDs and "my name is…" | Presidio needs large language-model downloads, which goes against "no install." The trade-off: plain first names aren't caught (a test documents this). Anything flagged as having an identifier goes to review. Presidio is on the pilot list. |
| Embeddings plus scikit-learn clustering for themes | The LLM picks from 6 fixed themes | Fixed themes can be counted and tested against an answer key, and the AI can't invent one. A new kind of confusion falls into "needs another explanation." |
| Plotly charts | Hand-built visuals (lenses, bars, week strip) | No dependencies, and a design that fits the clarity idea |
| Example topics: hype cycle, readiness, AI governance, blockchain | Objectives taken from our course modules 1–6: creative destruction, the creative force (engineers and applied scientists), technology creation (Arthur's increasing returns and the arc of technology), displacement of concepts (Schön, Adopt-Transform-Apply), invention-innovation-entrepreneurship, and diffusion (Rogers, the chasm) | The AI is only as good as the course context it gets, so the context should use the professor's own concepts. Technology readiness appears as the arc of technology in Week 3. |
| A separate support-request form | A support box linking to NYU's Wellness Exchange, never connected to the reflection | Real support should go to NYU's existing 24/7 service, not a new form we would have to staff |
| Within 24 hours | Each reflection takes seconds. 24 hours is the schedule for when faculty would check. | |

## Proposal KPIs: where we stand

| KPI | Target | Status |
|---|---|---|
| Feedback turnaround | Within 24 hours | Met in the prototype: all 120 are processed in minutes. Not tested with a real class. |
| AI classification accuracy | 80%+ agreement with human-reviewed labels | See [RESULTS.md](RESULTS.md). Final once the two-person check is complete. |
| Confusion theme detection | All planted themes found | See [RESULTS.md](RESULTS.md) |
| Privacy protection | No identifiers exposed to the AI or the dashboard | Met for every planted identifier: all go to review and never reach the AI. Not fully met in general, because plain first names aren't caught. |
