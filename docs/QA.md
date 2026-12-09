# Questions we expect, and how to answer them

Keep answers short. Say the number, then what it means.

**Why use an LLM at all? Why not a survey with checkboxes?**
Checkboxes only tell you what we already thought to ask. Students describe confusion in their own words, and the same problem comes out in many forms. Our keyword-rules comparison shows how much plain matching misses. The LLM is what turns free text into something countable.

**How do you know the AI is right?**
We wrote 120 reflections, each with an answer recorded before testing, and two of us labeled them independently. We compare the AI against that key and report every miss. The target was 80%. See RESULTS.md for where we landed. It's fictional data, so this shows the method works, not that it's production-ready.

**Your first test scored 42.5%. Why should we trust the second?**
Because we found out why the first one failed: the answer key was wrong, not the model. Every miss is listed, the Round 1 files are kept unchanged, and the new key was checked by two people who didn't see the expected answers. That's the method working as it should.

**Isn't it suspicious that you wrote the data and the answer key?**
Yes, and that's the main limit. It's why the next step is a larger set labeled by people outside the project, and held out from any prompt changes.

**What stops the AI from making things up?**
It can only answer with fixed values: one of the week's objectives, one of five labels, one of six themes. A JSON schema enforces that, and our code checks the answer again. It can't write free text, quotes or new themes. Anything invalid or under 70% confidence goes to a person.

**What if a student writes their name?**
Emails, phone numbers, student IDs and phrases like "my name is" are removed first, and the reflection goes to review, not the AI. A plain first name on its own isn't caught yet. We know that, a test documents it, and a pilot would use a proper tool like Presidio.

**Couldn't a professor still figure out who wrote something?**
They never see any text, only counts. Counts show only when 3 or more reflections agree. That lowers the risk but doesn't make identification impossible in a very small class, which is why we say "reduces risk," not "guarantees anonymity."

**What about a student in crisis?**
The AI never decides how someone feels. Requests for help skip the AI, go to a person, and the student is immediately shown NYU's 24/7 Wellness Exchange number. ClarityLens isn't a crisis channel, and the form says so.

**What about prompt injection?**
The reflection is passed as data, and the prompt says never to follow instructions inside it. Known attack phrases are caught before the AI. Even if one got through, the schema means the AI can only return labels. All 9 attack, identifier and help-request cases were held back.

**Is it biased against non-native speakers?**
We tested it, but only 3 examples, which is too few to say. A pilot needs many more real writing samples and a separate accuracy check per group.

**Why did you drop Streamlit and Presidio from the proposal?**
Streamlit and Presidio need installs. We wanted it to run anywhere and also work as a free browser demo. We kept Presidio on the pilot list because pattern matching misses plain names.

**How much would it cost?**
We didn't measure cost at scale. 120 reflections took about 4 minutes and a small amount of API credit. We'd measure real cost per course in the pilot.

**Isn't this just surveillance with extra steps?**
No screen shows one student, there's no export of individual answers, the text isn't stored, and grading or flagging students is listed as prohibited. The design can't support it.

**What would you do next?**
Finish the two-person labeling, re-run, build a 500+ reflection human-labeled set, get privacy approval, then pilot in one course for one term with a volunteer instructor.

**Who did what?**
Clara: problem framing, adoption, report. Amelie: course context, dataset, answer key. Sadman: prompt, labels, theme logic. Wes: the app, dashboard, demo. Ming: governance, privacy controls, testing and the failure log.

**Did you use AI to build this?**
Yes, AI coding assistants helped with code and documentation, which the course allows. We designed it, wrote and labeled the data, ran the tests, and can explain every part.
