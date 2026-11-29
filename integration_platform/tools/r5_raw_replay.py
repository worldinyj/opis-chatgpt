"""Read pinned Git objects and replay R5 adapters without writing to repository."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from r5_reference_adapter import resolve_model

CODES = {f'{prefix}{n}' for prefix, count in [('PA',3),('QA',4),('CO',4),('LA',8),('DM',3),('WE',4),('CL',4),('PI',4),('RC',2),('WP',4)] for n in range(1, count+1)}


def read_pinned(repo, pin):
    ref, path, expected = (pin[k] for k in ('ref','path','blob'))
    if not re.fullmatch(r'[0-9a-f]{40}', ref) or not re.fullmatch(r'[0-9a-f]{40}', expected):
        raise ValueError('full Git object IDs required')
    if not isinstance(path, str) or path.startswith('/') or '..' in path.split('/') or not path.endswith('.json'):
        raise ValueError('invalid pinned JSON path')
    def git(*args):
        return subprocess.check_output(['git','-C',str(repo),*args])
    actual = git('rev-parse', '--verify', ref+':'+path).decode().strip()
    if actual != expected:
        raise ValueError('Git blob mismatch: '+path)
    raw = git('cat-file','blob',expected)
    digest = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if digest != expected:
        raise ValueError('Git bytes mismatch: '+path)
    return json.loads(raw)


def case_replay(repo, row, base, supplement, overlays):
    doc = read_pinned(repo, row['source'])
    model = row['model']
    if model not in ('CHATGPT','GEMINI','CLAUDE'):
        raise ValueError('unknown model')
    entries = doc['entries'] if model == 'CHATGPT' else doc['attributes']
    if len(entries) != 40 or {e['code'] for e in entries} != CODES:
        raise ValueError('invalid 40-attribute set')
    if doc['queue_id'] != row['queue_id'] or doc['event_id'] != row['event_id']:
        raise ValueError('manifest identity mismatch')
    result = resolve_model(model, base, supplement, doc, overlays)
    if len(result['refs']) != row['expected_ref_count'] or result['locator_overlay_count'] != row['expected_overlay_count']:
        raise ValueError('reference or overlay count mismatch')
    if any(result.get(k) is not False for k in ('eligible','approved','can_ship','actual_data_import','historical_input_verified')):
        raise ValueError('unexpected approval flag')
    return dict(model=model,queue_id=row['queue_id'],source_blob=row['source']['blob'],refs=len(result['refs']),overlays=result['locator_overlay_count'])


def run(repo, manifest):
    inputs = manifest['inputs']
    keys = {(x['model'],x['queue_id']) for x in inputs}
    required = {(m,f'ROOT-{n:03}') for m in ('CHATGPT','GEMINI','CLAUDE') for n in range(1,39)}
    if len(inputs) != 114 or keys != required:
        raise ValueError('invalid 114-input manifest coverage')
    docs = {k:read_pinned(repo,p) for k,p in manifest['pins'].items()}
    def lookup(name):
        rows = docs[name]['records']; out = {r['queue_id']:r for r in rows}
        if len(rows) != 38 or len(out) != 38:
            raise ValueError('invalid neutral coverage')
        return out
    base, supp = lookup('base'), lookup('supplement')
    loc = docs['claude_locator']['records']
    records = [case_replay(repo,r,base[r['queue_id']],supp[r['queue_id']],[x for x in loc if x['queue_id']==r['queue_id']] if r['model']=='CLAUDE' else []) for r in inputs]
    if sum(r['overlays'] for r in records) != len(loc):
        raise ValueError('overlay coverage mismatch')
    return dict(status='REPLAY_EXECUTED_COUNTS_MATCH',records=records,cases=len(records),refs=sum(r['refs'] for r in records),overlays=sum(r['overlays'] for r in records),approved=False,eligible=False,can_ship=False,actual_data_import=False)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo',type=Path)
    parser.add_argument('manifest',type=Path)
    args=parser.parse_args()
    print(json.dumps(run(args.repo,json.loads(args.manifest.read_text(encoding='utf-8'))),ensure_ascii=False,indent=2))
