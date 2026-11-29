"""Generate a NEW, separately-versioned review-package overlay for the 8
GEMINI queues whose exception count changed under the actual E2B replay
(ROOT-001/004/005/011/012/021/022/025). Does not modify or delete the
R5-E1 GEMINI_PAGE_EXCEPTION_TRIAGE_V1.json records this reads from; it
only adds the actual-adapter-status fields alongside the preserved
original route/reason/decision fields. decision stays null and
semantic_verified stays false for every record -- this script makes no
eligibility or correctness determination."""
import argparse
import json
from pathlib import Path

from r5_gemini_exception_delta_audit import AFFECTED_QUEUES, build_actual_status_index

TRIAGE_V1_PATH = 'integration_platform/acceptance/c10_pre_r5/GEMINI_PAGE_EXCEPTION_TRIAGE_V1.json'


def build(repo, manifest):
    triage = json.loads((repo / TRIAGE_V1_PATH).read_text(encoding='utf-8'))
    actual_index = build_actual_status_index(repo, manifest)

    records = []
    for rec in triage['records']:
        if rec['queue_id'] not in AFFECTED_QUEUES:
            continue
        key = (rec['queue_id'], rec['owner_kind'], rec['owner_id'], rec['ref_index'])
        actual_status = actual_index.get(key, 'KEY_NOT_FOUND_IN_ACTUAL_RUN')
        new_rec = dict(rec)
        new_rec['actual_adapter_status_e2c'] = actual_status
        new_rec['resolved_under_current_adapter'] = (actual_status == 'ALL_UNIQUE_CANDIDATES')
        assert new_rec['decision'] is None
        assert new_rec['semantic_verified'] is False
        records.append(new_rec)

    by_queue = {}
    for r in records:
        by_queue.setdefault(r['queue_id'], dict(total=0, resolved=0))
        by_queue[r['queue_id']]['total'] += 1
        if r['resolved_under_current_adapter']:
            by_queue[r['queue_id']]['resolved'] += 1

    return dict(
        version='2.0',
        phase='C10-PRE-R5-E2C',
        scope='OVERLAY_OF_V1_TRIAGE_FOR_8_AFFECTED_QUEUES_ONLY',
        supersedes=None,
        overlays=TRIAGE_V1_PATH,
        note=('This file does NOT replace GEMINI_PAGE_EXCEPTION_TRIAGE_V1.json. '
              'Every original field (route, reason, candidates, decision, '
              'semantic_verified, eligible) is carried through unchanged. It adds '
              'actual_adapter_status_e2c, computed by actually executing '
              'r5_page_resolver/r5_reference_adapter against the pinned raw JSON, '
              'to show which of these records the CURRENT structural adapter still '
              'flags vs. no longer flags. A record with resolved_under_current_adapter '
              '= true is NOT semantically verified and NOT eligible for promotion; '
              'decision remains null and semantic_verified remains false exactly as '
              'in V1.'),
        affected_queues=list(AFFECTED_QUEUES),
        counts_by_queue=by_queue,
        total_records=len(records),
        total_resolved_under_current_adapter=sum(1 for r in records if r['resolved_under_current_adapter']),
        total_still_flagged=sum(1 for r in records if not r['resolved_under_current_adapter']),
        approved=False,
        can_ship=False,
        actual_data_import=False,
        eligible=False,
        records=records,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    print(json.dumps(build(args.repo, manifest), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
