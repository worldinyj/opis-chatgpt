"""Read-only registry of the 38 real events, derived from the same R5
pinned manifest used throughout E2B-E2H (no new source-of-truth
invented). Used by every Track D tool so they all agree on identity."""
import json
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'

_cache = None


def events():
    """List of dict(queue_id, event_id, metadata_path, metadata) for all
    38 events, sorted by queue_id. metadata is the full parsed
    metadata.yaml (including its 'analysis' block -- callers that must
    stay neutral, e.g. the independent-input-package builder, are
    responsible for stripping that block themselves; this registry is a
    read-only index, not a redaction policy)."""
    global _cache
    if _cache is not None:
        return _cache
    manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
    chatgpt_rows = {r['queue_id']: r for r in manifest['inputs'] if r['model'] == 'CHATGPT'}
    out = []
    for qid in sorted(chatgpt_rows):
        row = chatgpt_rows[qid]
        parts = Path(row['source']['path']).parts
        idx = parts.index('review_package')
        case_dir = REPO_ROOT.joinpath(*parts[:idx])
        meta_path = case_dir / 'metadata.yaml'
        metadata = yaml.safe_load(meta_path.read_text(encoding='utf-8')) if meta_path.is_file() else None
        out.append(dict(queue_id=qid, event_id=row['event_id'], case_dir=case_dir,
                         metadata_path=meta_path, metadata=metadata))
    _cache = out
    return out


def by_queue_id(queue_id):
    for e in events():
        if e['queue_id'] == queue_id:
            return e
    raise ValueError('unknown queue_id: ' + queue_id)
