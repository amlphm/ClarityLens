"""Merge two people's blind labels into the answer key.

1. Two teammates each fill in a copy of data/labeling_sheet.csv on their own,
   without looking at the answer key. Save them as data/labels_person1.csv and
   data/labels_person2.csv.
2. Run:  python3 check_labels.py
3. It writes both labels into data/answer_key.csv, shows how often you agreed,
   and lists every row where you disagreed or disagreed with the designed label.
   Talk those rows through, then type the agreed answer in final_label.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KEY = ROOT / 'data/answer_key.csv'
LABEL_COL = 'your_label (understood / confused / cannot_apply / unclear / off_topic)'
VALID = {'understood', 'confused', 'cannot_apply', 'unclear', 'off_topic'}


def read(name):
    p = ROOT / 'data' / name
    if not p.exists():
        raise SystemExit(f'Missing {p}. Copy data/labeling_sheet.csv, fill it in, and save it with this name.')
    out = {}
    for r in csv.DictReader(p.open()):
        label = r[LABEL_COL].strip().lower().replace("can't apply", 'cannot_apply').replace(' ', '_')
        if label and label not in VALID:
            raise SystemExit(f'{name}, {r["record_id"]}: "{label}" is not one of {sorted(VALID)}')
        out[r['record_id']] = label
    return out


a, b = read('labels_person1.csv'), read('labels_person2.csv')
rows = list(csv.DictReader(KEY.open()))
both = agree = 0
talk = []
for r in rows:
    r['labeler_1'], r['labeler_2'] = a.get(r['record_id'], ''), b.get(r['record_id'], '')
    if r['labeler_1'] and r['labeler_2']:
        both += 1
        agree += r['labeler_1'] == r['labeler_2']
        if r['labeler_1'] == r['labeler_2'] == r['expected_signal'] and not r['final_label']:
            r['final_label'] = r['expected_signal']
        elif not r['final_label']:
            talk.append(r)
with KEY.open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f'Both labeled: {both}/120. You agreed with each other on {agree} ({round(100*agree/max(both,1))}%).')
print(f'Settled automatically (both of you + designed label agree): {sum(1 for r in rows if r["final_label"])}')
print(f'Rows to talk through ({len(talk)}): type the agreed label in final_label in data/answer_key.csv')
for r in talk:
    print(f'  {r["record_id"]}: person1={r["labeler_1"]}, person2={r["labeler_2"]}, designed={r["expected_signal"]}')
