# ClarityLens

**A magnifying glass on class understanding.**

Students write a 2-minute reflection after class. An AI reads it against that week's learning objectives and tags it: *understood*, *confused*, or *can't apply yet*. The instructor gets a class-level picture within a day: what percentage of reflections are still confused about each objective, and the top things to revisit next class. The instructor never sees a single student's answer.

Final project for Emerging Technologies (MASY1-GC1800), NYU SPS, Fall 2026.
Team: Clara Angela, Amelie Pham, Wes Widjonarko, Sadman Khan, Ming Sherpa.

**[Try the demo in your browser](https://frackss.github.io/ClarityLens/)** (no install, no key)

![Faculty view](docs/screenshots/faculty.png)

## The problem

Instructors usually find out students are confused after the midterm or the course evaluation. By then it's too late to fix it for this class. Only some students speak up in class or come to office hours, and nobody has time to read 20 open-ended comments every week.

## What it does

| Space | What you can do |
|---|---|
| **Student** | Pick the part of class, write what clicked and what's still foggy, then get a *privacy receipt* showing exactly what was kept (the tag, never your words). |
| **Faculty** | Pick a week. See how foggy each objective is, the top themes (only if 3+ reflections share them), patterns that come back across weeks, and a ready-to-send "here's what you told us" message for the class. |
| **Behind the scenes** | The review queue for items a person must check, our test results, the guardrails, the course context the AI uses, and demo controls. |

## Run it on your laptop

You need Python 3.10 or newer. Nothing to install.

```
python3 app.py --port 8941
```

Open http://127.0.0.1:8941 and stop it with Ctrl+C. On Windows, use `py` instead of `python3`.

It works without an AI key: new reflections are read by the rules engine, and the dashboard replays our saved AI run if there is one for the current data.

### Turn on the live AI (optional)

```
python3 configure_ai.py        # asks for your Perplexity key and model, saves them in .env (never uploaded)
python3 app.py --port 8941     # the Student view now offers "Read by: AI"
```

## Test it

```
python3 -m unittest discover -s tests -v    # 21 checks on the engine and the app
python3 evaluate.py                         # rules engine vs. our answer key (free)
python3 evaluate.py --mode ai               # AI vs. our answer key (about 4 minutes, uses API credit)
python3 build_pages.py                      # rebuild the browser demo in docs/
node tests/test_pages.cjs                   # checks the browser demo gives the same numbers as Python
```

The latest numbers are in [docs/RESULTS.md](docs/RESULTS.md). `evaluate.py` rewrites that page each time it runs.

## How it works

```
reflection → remove names/emails/IDs → safety check → AI tags it using the week's objectives
           → 3-mention rule → faculty dashboard → instructor decides
```

Anything risky or uncertain goes to a person instead of the dashboard: prompt attacks, requests for personal help, anything with a name or ID, and anything the AI is less than 70% sure about. The AI never sees the first three.

## Documentation

| Doc | What's in it |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | The diagram, each component, and the AI prompt |
| [Testing](docs/TESTING.md) | How we built the dataset and answer key, what we measured, what went wrong |
| [Results](docs/RESULTS.md) | The latest numbers |
| [Governance](docs/GOVERNANCE.md) | Privacy, oversight, bias, security, prohibited uses, who is accountable |
| [Adoption](docs/ADOPTION.md) | Technology readiness, barriers, what a pilot needs, path to scale |
| [Proposal vs. build](docs/PROPOSAL_VS_BUILD.md) | What we proposed in October, what we built, and why things changed |
| [Demo script](docs/DEMO.md) | The 11-minute presentation, by speaker |
| [Data](data/README.md) | The 120 fictional reflections and the answer key |

## Files

```
app.py            local web app (Python standard library only)
engine.py         the pipeline: remove details, safety check, tag, count
prompts.txt       the instructions the AI gets with every reflection
evaluate.py       runs all 120 reflections and scores them against the answer key
check_labels.py   merges two people's blind labels into the answer key
configure_ai.py   saves your AI key locally in .env
build_pages.py    builds the browser demo in docs/
static/           the interface (HTML, CSS, JavaScript)
web/runtime.js    the browser-only version of the engine for GitHub Pages
data/             course context, reflections, answer key, labeling sheet
evidence/         saved test runs (round1/ is the first version of the data)
tests/            automated tests
```

## Limits

This is a prototype tested on fictional data, not a service for real students. Name removal only catches common patterns. Nothing stops one person from submitting twice, so we count reflections, not students. Before real use it would need a privacy review, an NYU-approved AI vendor agreement, a larger human-labeled test set, and a faculty pilot. See [Governance](docs/GOVERNANCE.md) and [Adoption](docs/ADOPTION.md).

## Use of AI tools

We used AI coding assistants to help write code and documentation, as the course allows. The team designed the system, wrote and labeled the dataset, ran the tests, and reviewed every file. We can explain how each part works.
