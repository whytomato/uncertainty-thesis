"""Validate original four-paragraph rule against retained real provider response."""
import pathlib,json
out=pathlib.Path(__file__).resolve().parents[1]
rows=json.loads((out/'business-results.json').read_text())
r=next(x for x in rows if x['kind']=='real_narration')
paragraphs=[x for x in r['text'].split('\n\n') if x.strip()]
assert len(paragraphs)<=4, f'Original prompt requires maximum4 paragraphs; actual{len(paragraphs)}'
