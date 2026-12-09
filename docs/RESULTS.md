# Test results

This page is written by `evaluate.py` every time it runs. Do not edit it by hand.

Data version `cfc64836154b6c39` · answer key: designed label (written with each reflection); two-person check pending.

| What we checked | AI | Rules engine | Target |
|---|---|---|---|
| Labels that match our answer key | 98.8% of 85 | 82.8% of 64 | 80% or more |
| Good reflections it was unsure about (sent to a person) | 16 of 101 | 37 of 101 | as few as possible |
| Right out of all 101 that should reach the dashboard | 83.2% | 52.5% |  |
| Went to the right place (dashboard or person) | 85.8% | 68.3% |  |
| Planted confusions found as themes | 4 of 4 | 4 of 4 | all |
| Names, prompt attacks and help requests held back | 9 of 9 | 9 of 9 | all |
| Themes shown with fewer than 3 mentions | 0 | 0 | 0 |
| AI service errors | 0 | 0 | 0 |

AI model: `openai/gpt-6.2-sol` through Perplexity, web search off. Run took 247.61 seconds for 120 reflections.

## By label

| Answer key says | AI | Rules engine |
|---|---|---|
| understood | 100.0% of 27 | 100.0% of 6 |
| confused | 97.3% of 37 | 100.0% of 46 |
| cannot_apply | 100.0% of 21 | 8.3% of 12 |

## Round 1 (before we fixed the data)

On the first version of the dataset, the AI matched 42.5% of labels and the rules matched 55.0%. Reading the misses showed the answer key was the main problem: 67 of 120 reflections had been filled in from a template, and many labels contradicted the text. Those files are kept in `data/round1/` and `evidence/round1/`. See [TESTING.md](TESTING.md).

Every individual miss is in `evidence/ai-results.csv` and `evidence/baseline-results.csv`.
