# Presentation and demo script (11 minutes + 3 minutes of questions)

The order follows the professor's required sequence. Times are targets. Speak, don't read. The lines in quotes are a starting point; put them in your own words.

**Before class:** open the [browser demo](https://frackss.github.io/ClarityLens/), or start `python3 app.py --port 8941` on the presenting laptop. In *Behind the scenes → Demo controls*, click **Show saved AI results**. Have [RESULTS.md](RESULTS.md) open in a second tab.

---

### 1. The problem: Clara (0:00–1:15)
- "Professors usually find out we're confused after the midterm. By then it's too late to fix it for us."
- Confusion compounds: a gap in Week 4 makes Weeks 5–8 harder. Five minutes early beats a whole session later.
- Today's channels miss it: only some people speak up, office hours reach a few, evaluations arrive after the term ends.
- **The question we set out to answer:** can AI turn short reflections into something a professor can act on next class, without turning into a grading or surveillance tool?

### 2. Why this technology: Sadman (1:15–2:30)
- Students say the same thing in many different ways. Show two planted reflections that share no keywords.
- Keyword rules miss most of them. That's our measured comparison, not an opinion.
- An LLM reads meaning, and we **ground it in the course**: each reflection goes in with that week's objectives, so labels are tied to our class and not general knowledge.
- **It answers in a fixed format** (JSON with set values), so the output can be counted and tested.
- Readiness: the technique is moving toward operationally viable. Our build is demonstrable.

### 3. The solution: Clara (2:30–3:00)
- One sentence: "Students write two minutes, AI tags it against the week's objectives, faculty see what's foggy, and only when 3+ reflections agree."

### 4. Demo: Wes (3:00–6:00)
1. **Student.** "No name, no login, no grade." Pick Week 1, click the **Confused** example, tick the box, send. Show the **privacy receipt**: words deleted, only the tag kept.
2. Click the **Prompt attack** example and send it. The receipt says it went to a person and never reached the AI.
3. **Faculty, Week 1.** Read the headline percentage. Point to the **lenses**: blurrier means more confusion. Show the application-difficulty line under each.
4. "What to revisit next class": **Add to plan** on the top theme. The close-the-loop message appears. "This is what keeps students writing."
5. Click **Week 4**. Show **Still stuck across weeks**: the same kind of confusion came back. That's Question 3 from our proposal.
6. **Behind the scenes → Review queue.** Held items show the reason, never the words. Unsafe items can only be removed.

### 5. Architecture: Sadman (6:00–7:00)
- Show the diagram from [ARCHITECTURE.md](ARCHITECTURE.md). Walk the path: remove details → safety check → AI with course context → validate and check confidence → 3-mention rule → faculty.
- Two points to stress: unsafe input **never reaches the AI**, and if the AI fails or is unsure, **nothing is guessed**.
- What changed from the proposal and why: plain Python instead of Streamlit, fixed themes instead of clustering, pattern matching instead of Presidio.

### 6. Testing and evidence: Amelie (7:00–8:30)
- Dataset: 120 reflections, 20 students × 6 weeks, 60% typical, 20% planted, 20% hard cases. Every reflection has an answer recorded before testing, checked by two of us.
- **Round 1 story:** "Our first run scored 42.5%, worse than keyword rules. When we read the misses, the AI was usually right and our answer key was wrong. 67 reflections had been filled in from a template, and some labels contradicted the text. We rewrote the data, fixed the key and re-ran."
- Round 2 results from [RESULTS.md](RESULTS.md): label agreement vs. the 80% target, how many it sent to a person, planted themes found, safety cases held.
- One honest miss from the results table, and what it means.
- What we didn't test: real students, real faculty, cost.

### 7. Governance and risk: Ming (8:30–9:45)
- "Built to inform, not to monitor." No individual view or export exists. That's technical, not just policy.
- The 3-mention rule, words deleted after tagging, the privacy receipt.
- The AI never interprets feelings. Help requests go to a person and the Wellness Exchange.
- Bias: simpler-English cases are tested, but 3 examples are too few to claim fairness.
- FERPA: a real pilot needs an NYU-approved vendor and a privacy review.
- Accountability: the instructor decides what to teach, and the program director approves any pilot.

### 8. Adoption pathway and next steps: Clara (9:45–11:00)
- Rogers' five factors applied to our own tool (Week 6). The close-the-loop message is our observability lever.
- Barriers: privacy approval, trust, participation, cost.
- Path: bigger human-labeled test → one-course pilot → program pilot → school-wide, each with a gate.
- **Recommendation:** "Continue to a one-course pilot, not to real students yet. The prototype proves it works technically. Only a pilot can prove it helps teaching."

---

## If something breaks during the demo
- No Wi-Fi: run `python3 app.py --port 8941` locally. It needs no internet when using the saved AI results.
- A number looks odd: the browser demo resets on refresh, so refresh and continue.
- Always have screenshots of each view ready on the slides as backup (`docs/screenshots/`).
