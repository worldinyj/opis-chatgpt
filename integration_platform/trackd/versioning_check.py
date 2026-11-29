"""Track D-7: version/traceability convention for the NEW independent
ChatGPT re-analysis, kept separate from the existing (legacy) analysis.

Convention: new analysis output always goes under
'chatgpt/cases/<year>/<event_id>/v<N>/<filename>' (mirroring gemini/
claude's own existing layout), never under the legacy
'cases/<event_id>/...' tree. A given version directory (v1, v2, ...) is
written at most once: if a path already exists, the next revision must
use a new, higher v<N>, never overwrite an existing one -- this applies
even to this tool's own candidate check, which refuses to approve
overwriting an existing file.
"""
import argparse
import re
from pathlib import Path

from event_registry import by_queue_id

REPO_ROOT = Path(__file__).resolve().parents[2]
PATTERN = re.compile(r'^chatgpt/cases/(\d{4})/([^/]+)/v(\d+)/[^/]+$')
LEGACY_PREFIXES = ('cases/',)  # the pre-existing ChatGPT analysis tree; never a valid target


def classify(candidate_rel_path, queue_id=None):
    """candidate_rel_path: path string relative to the repo root, as it
    would be written. Returns dict(ok: bool, reason: str, ...). Never
    writes anything; this is a pre-flight check only."""
    rel = candidate_rel_path.replace('\\', '/')

    if any(rel.startswith(p) for p in LEGACY_PREFIXES):
        return dict(ok=False, reason='LEGACY_PATH_NEVER_A_VALID_TARGET', path=rel)

    m = PATTERN.match(rel)
    if not m:
        return dict(ok=False, reason='DOES_NOT_MATCH_chatgpt/cases/<year>/<event_id>/v<N>/<file>', path=rel)

    year, event_id, version = m.group(1), m.group(2), int(m.group(3))
    if version < 1:
        return dict(ok=False, reason='VERSION_MUST_BE_POSITIVE', path=rel)

    if queue_id is not None:
        expected_event_id = by_queue_id(queue_id)['event_id']
        if event_id != expected_event_id:
            return dict(ok=False, reason=f'EVENT_ID_MISMATCH: path has {event_id!r}, '
                                          f'queue_id {queue_id} is {expected_event_id!r}', path=rel)

    target = REPO_ROOT / rel
    if target.exists():
        return dict(ok=False, reason='TARGET_ALREADY_EXISTS_USE_A_NEW_VERSION_NUMBER', path=rel,
                     existing_versions=_existing_versions(year, event_id))

    return dict(ok=True, reason='VALID_NEW_VERSIONED_PATH', path=rel, year=year, event_id=event_id,
                version=version, existing_versions=_existing_versions(year, event_id))


def _existing_versions(year, event_id):
    base = REPO_ROOT / 'chatgpt' / 'cases' / year / event_id
    if not base.is_dir():
        return []
    return sorted(p.name for p in base.iterdir() if p.is_dir() and re.fullmatch(r'v\d+', p.name))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate_path')
    parser.add_argument('--queue-id')
    args = parser.parse_args()
    import json
    print(json.dumps(classify(args.candidate_path, args.queue_id), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
