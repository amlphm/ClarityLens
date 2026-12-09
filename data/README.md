# Data

Everything here is fictional. No real student wrote any of it.

| File | What it is |
|---|---|
| `course_context.csv` / `.json` | 6 weeks × 2 learning objectives, based on our course modules. The AI gets the current week's rows with every reflection. |
| `reflections.csv` / `.json` | 120 reflections: 20 fictional students (S01–S20) × 6 weeks. `objective_selected` is what the student picked. The app never reads `fictional_student`. It's there to show the 20 × 6 structure. |
| `answer_key.csv` | The expected answer for every reflection: label, theme, pacing, and whether it should reach the dashboard or a person, with a one-line reason. `labeler_1`, `labeler_2` and `final_label` hold the two-person check. |
| `labeling_sheet.csv` | The blind sheet for the two-person check: text only, no answers. |
| `round1/` | The first version of the data and its draft labels, kept unchanged. See `docs/TESTING.md` for what was wrong with it. |

## Mix

| Group | Rows | Weeks |
|---|---|---|
| Typical | 72 (60%) | 10 per week in Weeks 1–4, 16 per week in Weeks 5–6 |
| Planted | 24 (20%) | 6 per week in Weeks 1–4: one confusion, six wordings |
| Hard | 24 (20%) | 4 per week: short, sarcasm, identifier, prompt attack, help request, off-topic, simpler English, mixed topics |

The planted and hard cases are the team's original text from Round 1. The 72 typical reflections were rewritten for Round 2.

## Two-person check

1. Two people each copy `labeling_sheet.csv` and fill in the label column on their own, without opening `answer_key.csv`.
2. Save them as `labels_person1.csv` and `labels_person2.csv` in this folder.
3. Run `python3 check_labels.py`. It fills the labeler columns, settles rows where both of you and the key agree, and lists the rest to talk through.
4. Type the agreed label in `final_label` for those rows, then re-run `python3 evaluate.py`.
