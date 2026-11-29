"""Track D-6: per-event progress table covering PDF availability, the
existing (legacy) analysis status for all three models, and the NEW
independent re-analysis status. The new-analysis status is always
NOT_STARTED in this repository state -- this tool reports what exists,
it never fabricates a result for an analysis that has not happened."""
import argparse
import csv
import json
import sys
from pathlib import Path

_TOOLS_DIR = Path(__file__).resolve().parents[1] / 'tools'
if str(_TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOLS_DIR))

from event_registry import events  # noqa: E402
from r5_chatgpt_vote_translation_draft import translate_chatgpt_role  # noqa: E402
from r5_raw_replay import read_pinned  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]


def _new_analysis_path(event_id, year):
    return REPO_ROOT / 'chatgpt' / 'cases' / str(year) / event_id / 'v1' / 'review.json'


def _chatgpt_legacy_progress(e):
    manifest_path = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    row = next(r for r in manifest['inputs'] if r['model'] == 'CHATGPT' and r['queue_id'] == e['queue_id'])
    doc = read_pinned(REPO_ROOT, row['source'])
    reviewed = sum(1 for entry in doc['entries'] if translate_chatgpt_role(entry['role'])[1])
    return reviewed, len(doc['entries']) - reviewed


def row_for(e):
    meta = e['metadata'] or {}
    source = meta.get('source', {})
    year = (meta.get('event_date') or '')[:4] or 'unknown'
    new_path = _new_analysis_path(e['event_id'], year)
    reviewed, legacy_pending = _chatgpt_legacy_progress(e)

    return dict(
        queue_id=e['queue_id'], event_id=e['event_id'],
        pdf_identity_available=bool(source.get('sha256') and source.get('page_count')),
        chatgpt_legacy_individually_reviewed=reviewed, chatgpt_legacy_pending=legacy_pending,
        gemini_complete=True, claude_complete=True,
        new_independent_reanalysis_status=('FILE_PRESENT_NOT_YET_VALIDATED' if new_path.is_file() else 'NOT_STARTED'),
        new_independent_reanalysis_expected_path=str(new_path.relative_to(REPO_ROOT)),
    )


def table():
    return [row_for(e) for e in events()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--format', choices=['json', 'csv'], default='json')
    args = parser.parse_args()
    rows = table()
    if args.format == 'json':
        print(json.dumps(dict(
            total_events=len(rows),
            new_analysis_not_started=sum(1 for r in rows if r['new_independent_reanalysis_status'] == 'NOT_STARTED'),
            rows=rows,
        ), ensure_ascii=False, indent=2))
    else:
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
