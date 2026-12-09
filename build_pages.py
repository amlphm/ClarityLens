"""Build the browser-only demo in docs/ for GitHub Pages.

    python3 build_pages.py

It copies the same front end the local app uses and bundles the data and saved
results. It never copies .env or any key. The demo makes no AI calls: new
reflections typed into it are read by the rules engine in the browser.
"""
import json, shutil
from pathlib import Path
from engine import CONTEXT, classify
from app import live_rows, evidence

ROOT = Path(__file__).resolve().parent
out = ROOT / 'docs'
assets = out / 'demo'
assets.mkdir(parents=True, exist_ok=True)

reflections = json.loads((ROOT / 'data/reflections.json').read_text())
baseline = [{**classify(r['reflection_text'], r['objective_selected'], r['week']), 'id': r['record_id'], 'synthetic': True} for r in reflections]
live = live_rows()
banner = ('<b>Browser demo.</b> The dashboard shows our saved AI run. Anything you type in the Student view is read by the rules engine in your browser. '
          'Nothing leaves this tab, and refreshing resets it. <a href="https://github.com/Frackss/ClarityLens">Code and setup</a>')
if not live:
    banner = ('<b>Browser demo.</b> Showing the rules engine. The AI run for the updated data hasn\'t been added yet. '
              'Refreshing resets everything. <a href="https://github.com/Frackss/ClarityLens">Code and setup</a>')
bundle = {'context': CONTEXT, 'baseline': baseline, 'live': live, 'evidence': evidence(), 'banner': banner, 'provider': 'Perplexity'}
(assets / 'bundle.js').write_text('window.CLARITY_BUNDLE = ' + json.dumps(bundle, ensure_ascii=True) + ';\n')
for src, dst in [('web/runtime.js', 'runtime.js'), ('static/style.css', 'style.css'), ('static/app.js', 'app.js')]:
    shutil.copyfile(ROOT / src, assets / dst)
html = (ROOT / 'static/index.html').read_text()
html = html.replace('href="/style.css"', 'href="./demo/style.css"').replace(
    '<script src="/app.js" defer></script>',
    '<script src="./demo/bundle.js" defer></script><script src="./demo/runtime.js" defer></script><script src="./demo/app.js" defer></script>')
(out / 'index.html').write_text(html)
(out / '.nojekyll').touch()
print('Built docs/ for GitHub Pages ' + ('(with saved AI results).' if live else '(rules engine only; run the AI evaluation, then rebuild).'))
