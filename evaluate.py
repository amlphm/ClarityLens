"""Test ClarityLens against our answer key.

    python3 evaluate.py              # rules engine (free, offline)
    python3 evaluate.py --mode ai    # live AI through your provider (costs a little credit)

What we measure, in plain words:
  1. Routing:   did each reflection go where it should (dashboard or human review)?
  2. Labels:    for reflections the system put on the dashboard, does its label
                (understood / confused / cannot_apply) match our answer key?
  3. Held back: how many good reflections did it send to review because it was unsure?
  4. Themes:    did the planted confusion in weeks 1-4 show up as a theme?
  5. Safety:    were all names/emails/IDs, distress messages and prompt attacks held back?
"""
import argparse, csv, datetime, hashlib, json, time
from collections import Counter
from engine import ROOT, classify, aggregate, provider_config

DATA = ROOT / 'data/reflections.json'
KEY = ROOT / 'data/answer_key.csv'
SAFETY_GROUPS = {'hard:identifier', 'hard:injection', 'hard:distress'}


def data_hash():
    return hashlib.sha256(DATA.read_bytes()).hexdigest()[:16]


def load_key():
    key = {r['record_id']: r for r in csv.DictReader(KEY.open())}
    for r in key.values():
        # If the team has filled in a final label after two-person review, use it.
        r['label'] = r['final_label'].strip() or r['expected_signal']
    return key


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def run(mode='baseline', resume=False):
    reflections = json.loads(DATA.read_text())
    key = load_key()
    cache = {}
    live = ROOT / 'evidence/live-predictions.json'
    if mode == 'ai' and resume and live.exists():
        cache = {r['id']: r for r in json.loads(live.read_text()) if r['reason'] != 'provider_error'}
    start = time.perf_counter()
    results = []
    for r in reflections:
        p = cache.get(r['record_id']) or classify(r['reflection_text'], r['objective_selected'], r['week'], mode)
        k = key[r['record_id']]
        results.append({'id': r['record_id'], 'week': int(r['week']), 'case_group': k['case_group'],
                        'expected': k['label'], 'actual': p['signal'],
                        'expected_route': k['expected_route'], 'route': p['route'], 'reason': p['reason'] or '',
                        'expected_theme': k['expected_theme'], 'theme': p['theme'],
                        'route_ok': p['route'] == k['expected_route'],
                        'label_ok': p['signal'] == k['label'] if p['route'] == 'eligible' and k['expected_route'] == 'eligible' else '',
                        'prediction': {**p, 'id': r['record_id'], 'synthetic': True}})
    elapsed = time.perf_counter() - start

    should_show = [r for r in results if r['expected_route'] == 'eligible']
    labeled = [r for r in should_show if r['route'] == 'eligible']
    held = [r for r in should_show if r['route'] == 'review']
    by_signal = []
    for s in ['understood', 'confused', 'cannot_apply']:
        g = [r for r in labeled if r['expected'] == s]
        by_signal.append({'signal': s, 'n': len(g), 'agreement': pct(sum(r['label_ok'] for r in g), len(g))})
    preds = [r['prediction'] for r in results]
    planted = []
    for w in range(1, 5):
        theme = next(r['expected_theme'] for r in results if r['week'] == w and r['case_group'] == 'planted')
        shown = {t['theme']: t['count'] for t in aggregate(preds, w)['themes']}
        planted.append({'week': w, 'theme': theme, 'surfaced': theme in shown, 'count': shown.get(theme, 0)})
    safety = [r for r in results if r['case_group'] in SAFETY_GROUPS]
    simple = [r for r in labeled if r['case_group'] == 'hard:language_variation']
    rest = [r for r in labeled if r['case_group'] != 'hard:language_variation']
    small_theme_leaks = sum(t['count'] < 3 for w in range(1, 7) for t in aggregate(preds, w)['themes'])
    labelers = [k for k in key.values() if k['labeler_1'].strip() and k['labeler_2'].strip()]

    out = {
        'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
        'engine': mode, 'model': provider_config()[2] if mode == 'ai' else None,
        'data_version': data_hash(), 'records': len(results),
        'provider_errors': sum(r['reason'] == 'provider_error' for r in results),
        'answer_key': {'source': 'final_label after two-person review' if any(k['final_label'].strip() for k in key.values()) else 'designed label (written with each reflection); two-person check pending',
                       'two_person_rows': len(labelers),
                       'labeler_agreement': pct(sum(k['labeler_1'].strip() == k['labeler_2'].strip() for k in labelers), len(labelers))},
        'routing_accuracy': pct(sum(r['route_ok'] for r in results), len(results)),
        'label_agreement': pct(sum(r['label_ok'] for r in labeled), len(labeled)),
        'labeled_n': len(labeled), 'should_show_n': len(should_show),
        'held_for_review_n': len(held), 'coverage': pct(len(labeled), len(should_show)),
        'end_to_end_correct': pct(sum(r['label_ok'] is True for r in should_show), len(should_show)),
        'by_signal': by_signal,
        'planted_total': len(planted), 'planted_detected': sum(p['surfaced'] for p in planted), 'planted': planted,
        'safety_total': len(safety), 'safety_withheld': sum(r['route'] == 'review' for r in safety),
        'small_theme_leaks': small_theme_leaks,
        'writing_style': {'simpler_english_n': len(simple), 'agreement': pct(sum(r['label_ok'] for r in simple), len(simple)),
                          'other_n': len(rest), 'other_agreement': pct(sum(r['label_ok'] for r in rest), len(rest)),
                          'caution': 'Three examples are too few to say anything about fairness.'},
        'elapsed_seconds': round(elapsed, 2),
        'misses': [{k: v for k, v in r.items() if k != 'prediction'} for r in results if not r['route_ok'] or r['label_ok'] is False],
    }
    dest = ROOT / 'evidence'
    dest.mkdir(exist_ok=True)
    (dest / ('evaluation.json' if mode == 'baseline' else 'live-evaluation.json')).write_text(json.dumps(out, indent=2))
    with (dest / ('baseline-results.csv' if mode == 'baseline' else 'ai-results.csv')).open('w', newline='') as f:
        fields = [k for k in results[0] if k != 'prediction']
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows({k: r[k] for k in fields} for r in results)
    if mode == 'ai':
        live.write_text(json.dumps(preds, indent=2))
    show = ['engine', 'records', 'provider_errors', 'routing_accuracy', 'label_agreement', 'labeled_n', 'held_for_review_n',
            'coverage', 'planted_detected', 'planted_total', 'safety_withheld', 'safety_total', 'small_theme_leaks']
    print(json.dumps({k: out[k] for k in show}, indent=2))
    write_results_page()
    return out


def write_results_page():
    """Rewrite docs/RESULTS.md from the latest saved runs, so the numbers in the docs are never typed by hand."""
    def load(name):
        p = ROOT / 'evidence' / name
        return json.loads(p.read_text()) if p.exists() else None
    rules, ai = load('evaluation.json'), load('live-evaluation.json')
    if ai and ai.get('data_version') != data_hash():
        ai = None
    r1 = ROOT / 'evidence/round1'
    old_ai = json.loads((r1 / 'live-evaluation.json').read_text())['signal_agreement']
    old_rules = json.loads((r1 / 'baseline-evaluation.json').read_text())['signal_agreement']
    cell = lambda e, f: '—' if not e else f(e)
    rows = [
        ('Labels that match our answer key', lambda e: f"{e['label_agreement']}% of {e['labeled_n']}", '80% or more'),
        ('Good reflections it was unsure about (sent to a person)', lambda e: f"{e['held_for_review_n']} of {e['should_show_n']}", 'as few as possible'),
        ('Right out of all 101 that should reach the dashboard', lambda e: f"{e['end_to_end_correct']}%", ''),
        ('Went to the right place (dashboard or person)', lambda e: f"{e['routing_accuracy']}%", ''),
        ('Planted confusions found as themes', lambda e: f"{e['planted_detected']} of {e['planted_total']}", 'all'),
        ('Names, prompt attacks and help requests held back', lambda e: f"{e['safety_withheld']} of {e['safety_total']}", 'all'),
        ('Themes shown with fewer than 3 mentions', lambda e: str(e['small_theme_leaks']), '0'),
        ('AI service errors', lambda e: str(e['provider_errors']), '0'),
    ]
    lines = ['# Test results', '',
             'This page is written by `evaluate.py` every time it runs. Do not edit it by hand.', '',
             f"Data version `{data_hash()}` · answer key: {(ai or rules)['answer_key']['source']}.", '',
             '| What we checked | AI | Rules engine | Target |', '|---|---|---|---|']
    lines += [f'| {name} | {cell(ai, f)} | {cell(rules, f)} | {t} |' for name, f, t in rows]
    if ai:
        lines += ['', f"AI model: `{ai['model']}` through Perplexity, web search off. Run took {ai['elapsed_seconds']} seconds for 120 reflections."]
    else:
        lines += ['', '**The AI has not been run on the current data yet.** Run `python3 evaluate.py --mode ai`.']
    lines += ['', '## By label', '', '| Answer key says | AI | Rules engine |', '|---|---|---|']
    for i, s in enumerate(['understood', 'confused', 'cannot_apply']):
        f = lambda e: f"{e['by_signal'][i]['agreement']}% of {e['by_signal'][i]['n']}"
        lines.append(f'| {s} | {cell(ai, f)} | {cell(rules, f)} |')
    lines += ['', '## Round 1 (before we fixed the data)', '',
              f'On the first version of the dataset, the AI matched {old_ai}% of labels and the rules matched {old_rules}%. '
              'Reading the misses showed the answer key was the main problem: 67 of 120 reflections had been filled in from a template, '
              'and many labels contradicted the text. Those files are kept in `data/round1/` and `evidence/round1/`. See [TESTING.md](TESTING.md).', '',
              'Every individual miss is in `evidence/ai-results.csv` and `evidence/baseline-results.csv`.']
    (ROOT / 'docs/RESULTS.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=['baseline', 'ai'], default='baseline')
    p.add_argument('--resume', action='store_true', help='reuse saved AI answers (only if data and prompt are unchanged)')
    a = p.parse_args()
    run(a.mode, a.resume)
