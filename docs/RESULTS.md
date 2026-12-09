# Test results

This page is written by `evaluate.py` every time it runs. Do not edit it by hand.

Data version `d0018363d027ef42` · answer key: designed label (written with each reflection); two-person check pending.

| What we checked | AI | Rules engine | Target |
|---|---|---|---|
| Labels that match our answer key | — | 84.1% of 63 | 80% or more |
| Good reflections it was unsure about (sent to a person) | — | 38 of 101 | as few as possible |
| Right out of all 101 that should reach the dashboard | — | 52.5% |  |
| Went to the right place (dashboard or person) | — | 67.5% |  |
| Planted confusions found as themes | — | 4 of 4 | all |
| Names, prompt attacks and help requests held back | — | 9 of 9 | all |
| Themes shown with fewer than 3 mentions | — | 0 | 0 |
| AI service errors | — | 0 | 0 |

**The AI has not been run on the current data yet.** Run `python3 evaluate.py --mode ai`.

## By label

| Answer key says | AI | Rules engine |
|---|---|---|
| understood | — | 100.0% of 7 |
| confused | — | 100.0% of 45 |
| cannot_apply | — | 9.1% of 11 |

## Round 1 (before we fixed the data)

On the first version of the dataset, the AI matched 42.5% of labels and the rules matched 55.0%. Reading the misses showed the answer key was the main problem: 67 of 120 reflections had been filled in from a template, and many labels contradicted the text. Those files are kept in `data/round1/` and `evidence/round1/`. See [TESTING.md](TESTING.md).

Every individual miss is in `evidence/ai-results.csv` and `evidence/baseline-results.csv`.
