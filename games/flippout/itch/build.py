#!/usr/bin/env python3
"""Build the itch.io deploy zip: games/flippout/itch/flippout_<VERSION>.zip.

Source of truth for shop secrets: games/flippout/flippout-secrets.json
(SAVE in DEV mode writes that file). This script syncs flippout-secrets.js
from the JSON and packs the zip. Dev mode (flippout-dev.js) is left out.
Older zips are moved into itch/archive/.
"""
import glob, json, os, shutil, zipfile

here = os.path.dirname(os.path.abspath(__file__))
game = os.path.dirname(here)
version = open(os.path.join(game, 'VERSION'), encoding='utf-8').read().strip()
out = os.path.join(here, 'flippout_%s.zip' % version)

json_path = os.path.join(game, 'flippout-secrets.json')
js_path = os.path.join(game, 'flippout-secrets.js')
raw = open(json_path, encoding='utf-8').read().strip() or '{}'
data = json.loads(raw)  # validate
pretty = json.dumps(data, indent=2, ensure_ascii=False)
if not pretty.endswith('\n'):
    pretty += '\n'
open(json_path, 'w', encoding='utf-8').write(pretty)
secrets_js = (
    '// Generated from flippout-secrets.json by itch/build.py — edit the JSON or SAVE from DEV.\n'
    '// Format: { "<tab>": { "stage": <1..N>, "obs": "bumper"|"block"|"brick"|"boss", "idx": <optional> } }, tab 0 UPS … 4 HARD\n'
    '// Optional: "bgmap": { "<cluster>": "<background>" }\n'
    'window.FLIPPOUT_SECRETS = %s;\n' % json.dumps(data, ensure_ascii=False, separators=(',', ':'))
)
open(js_path, 'w', encoding='utf-8').write(secrets_js)

archive = os.path.join(here, 'archive')
os.makedirs(archive, exist_ok=True)
for old in glob.glob(os.path.join(here, 'flippout_*.zip')):
    if old != out:
        shutil.move(old, os.path.join(archive, os.path.basename(old)))

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    # the dev mode (flippout-dev.js + its script tag) never goes into the deploy zip
    html = open(os.path.join(game, 'index.html'), encoding='utf-8').read()
    html = ''.join(l for l in html.splitlines(True) if 'flippout-dev.js' not in l)
    z.writestr('index.html', html)
    z.writestr('flippout-secrets.js', secrets_js)
    z.write(json_path, 'flippout-secrets.json')
    for f in ('flippout.js', 'flippout.css', 'LICENSE'):
        z.write(os.path.join(game, f), f)
print('built', out)
print('secrets', json.dumps(data, ensure_ascii=False))
