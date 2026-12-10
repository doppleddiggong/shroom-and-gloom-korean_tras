"""Build translations-data.json for the data patcher from artifacts/translations.json.

Needs the maintainer's extracted English inventory (.work/inventory/catalog.json,
from tools/inspect_assets.py + tools/catalog.py) to see where the game hides a
count of one. The output contains only Korean text and source hashes.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from patcher import adapt_for_data_mode

ROOT = Path(__file__).resolve().parents[2]
translations = json.loads((ROOT / 'artifacts/translations.json').read_text('utf-8'))
english = {e['table'] + '/' + e['key']: e['en'] for e in
           json.loads((ROOT / '.work/inventory/catalog.json').read_text('utf-8'))}
joiners = adapt_for_data_mode(translations, english)
out = ROOT / 'artifacts/translations-data.json'
out.write_text(json.dumps(translations, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
print('data-mode entries', len(translations), 'blanked joiners', sorted(joiners))
