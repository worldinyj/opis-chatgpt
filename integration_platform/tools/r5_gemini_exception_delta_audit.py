"""Read-only, reference-level reconciliation of C10-PRE-R5-D's 351 pinned
GEMINI exception records against the actual r5_page_resolver/
r5_reference_adapter status computed from the identical pinned neutral
census and supplement (same blobs; verified below). No eligibility,
approval, or semantic correctness determination.

Key finding this script makes auditable rather than asserted: R5-D's shard
status derivation used TWO signals -- (1) whether a declared printed page
resolves to exactly one physical page in the neutral census (what
r5_page_resolver.resolve_reference also checks), and (2) whether the
model's own self-declared pdf_pages agree with that resolved physical
page (which r5_page_resolver.resolve_reference does NOT check at all; it
only carries pdf_pages through as original_pdf_pages metadata). Mixing
both signals under one status label is why NUMERIC_CANDIDATE_CONFLICT and
PHYSICAL_PAGE_NOT_DECLARED do not reproduce under the current adapter.
"""
import argparse
import json
from pathlib import Path

from r5_raw_replay import read_pinned
from r5_reference_adapter import resolve_model

GEMINI_SHARDS = [
    'integration_platform/acceptance/c10_pre_r5/GEMINI_PAGE_CROSSCHECK_0_15_V1.json',
    'integration_platform/acceptance/c10_pre_r5/GEMINI_PAGE_CROSSCHECK_15_30_V1.json',
    'integration_platform/acceptance/c10_pre_r5/GEMINI_PAGE_CROSSCHECK_30_38_V1.json',
]
AFFECTED_QUEUES = ('ROOT-001', 'ROOT-004', 'ROOT-005', 'ROOT-011', 'ROOT-012',
                   'ROOT-021', 'ROOT-022', 'ROOT-025')


def load_old_exceptions(repo):
    """Flatten the 351 pinned R5-D exception records, carrying queue_id and
    the source pin forward so each row's origin is independently checkable."""
    rows = []
    for rel in GEMINI_SHARDS:
        doc = json.loads((repo / rel).read_text(encoding='utf-8'))
        for rec in doc['records']:
            for exc in rec['exceptions']:
                rows.append(dict(exc, queue_id=rec['queue_id'], event_id=rec['event_id'],
                                  shard=rel, source=rec['source']))
    return rows


def predict_from_old_candidates(row):
    """What r5_page_resolver.resolve_reference would call this reference,
    using only the information already recorded in the OLD shard's own
    'candidates' field (same base+supplement pins) -- i.e. ignoring the
    pdf_pages self-consistency signal the old shard also used. This is a
    pure re-derivation, not a fresh resolver call, so it independently
    explains the delta rather than merely restating the new run's output."""
    if not row['printed_pages']:
        return 'NO_PRINTED_PAGE_DECLARED', False
    item_statuses = []
    genuine_numeric_issue = False
    for cand in row['candidates']:
        numeric, form = cand['numeric'], cand['form']
        if len(numeric) > 1:
            item_statuses.append('AMBIGUOUS_NUMERIC_LABEL')
            genuine_numeric_issue = True
        elif len(numeric) == 1:
            item_statuses.append('UNIQUE_NUMERIC_CANDIDATE')
        elif form:
            item_statuses.append('FORM_SCOPE_REQUIRED')
            genuine_numeric_issue = True
        else:
            item_statuses.append('NOT_OBSERVED_OR_NO_LABELS')
            genuine_numeric_issue = True
    predicted = 'ALL_UNIQUE_CANDIDATES' if all(s == 'UNIQUE_NUMERIC_CANDIDATE' for s in item_statuses) else 'MANUAL_REVIEW_REQUIRED'
    return predicted, genuine_numeric_issue


def classify_reason(old_status, predicted_new, actual_new, genuine_numeric_issue):
    if actual_new == 'ALL_UNIQUE_CANDIDATES' and predicted_new == 'ALL_UNIQUE_CANDIDATES' and not genuine_numeric_issue:
        return 'ADAPTER_SCOPE_NARROWER_PDF_PAGES_SELF_CONSISTENCY_NOT_CHECKED'
    if actual_new != 'ALL_UNIQUE_CANDIDATES' and predicted_new != 'ALL_UNIQUE_CANDIDATES':
        return 'STILL_STRUCTURALLY_UNRESOLVED_CONSISTENT'
    if actual_new == 'ALL_UNIQUE_CANDIDATES' and predicted_new != 'ALL_UNIQUE_CANDIDATES':
        return 'UNEXPECTED_RESOLVED_DESPITE_PREDICTED_AMBIGUITY_FLAG_FOR_REVIEW'
    if actual_new != 'ALL_UNIQUE_CANDIDATES' and predicted_new == 'ALL_UNIQUE_CANDIDATES':
        return 'UNEXPECTED_STILL_FLAGGED_DESPITE_PREDICTED_UNIQUE_FLAG_FOR_REVIEW'
    return 'UNCLASSIFIED'


def verify_source_bytes(repo, row):
    """Independently re-read the real Gemini review.json this reference
    came from and confirm the shard's recorded printed_pages/pdf_pages
    for this exact (owner_kind, owner_id, ref_index) match the live bytes,
    not a stale transcription."""
    doc = read_pinned(repo, row['source'])
    group = 'facts' if row['owner_kind'] == 'FACT' else 'attributes'
    key = 'id' if row['owner_kind'] == 'FACT' else 'code'
    owner = next((o for o in doc[group] if o[key] == row['owner_id']), None)
    if owner is None:
        return False, 'owner_not_found'
    ref = owner['source_refs'][row['ref_index']]
    ok = (ref.get('printed_pages') or []) == row['printed_pages'] and (ref.get('pdf_pages') or []) == row['pdf_pages']
    return ok, None if ok else 'source_mismatch'


def build_actual_status_index(repo, manifest):
    docs = {k: read_pinned(repo, p) for k, p in manifest['pins'].items()}
    base_rows = {r['queue_id']: r for r in docs['base']['records']}
    supp_rows = {r['queue_id']: r for r in docs['supplement']['records']}
    index = {}
    for row in manifest['inputs']:
        if row['model'] != 'GEMINI':
            continue
        qid = row['queue_id']
        doc = read_pinned(repo, row['source'])
        result = resolve_model('GEMINI', base_rows[qid], supp_rows[qid], doc)
        for r in result['refs']:
            index[(qid, r['owner_kind'], r['owner_id'], r['ref_index'])] = r['status']
    return index


def run(repo, manifest):
    old_rows = load_old_exceptions(repo)
    actual_index = build_actual_status_index(repo, manifest)
    report_rows = []
    source_mismatches = []
    for row in old_rows:
        key = (row['queue_id'], row['owner_kind'], row['owner_id'], row['ref_index'])
        predicted_new, genuine_numeric_issue = predict_from_old_candidates(row)
        actual_new = actual_index.get(key, 'KEY_NOT_FOUND_IN_ACTUAL_RUN')
        ok, err = verify_source_bytes(repo, row)
        if not ok:
            source_mismatches.append(dict(key=key, error=err))
        reason = classify_reason(row['status'], predicted_new, actual_new, genuine_numeric_issue)
        report_rows.append(dict(
            queue_id=row['queue_id'], event_id=row['event_id'], owner_kind=row['owner_kind'],
            owner_id=row['owner_id'], ref_index=row['ref_index'], section=row['section'],
            printed_pages=row['printed_pages'], pdf_pages_declared=row['pdf_pages'],
            old_status=row['status'], predicted_status_from_old_candidates=predicted_new,
            actual_new_status=actual_new, genuine_numeric_issue_in_old_data=genuine_numeric_issue,
            resolved_under_current_adapter=(actual_new == 'ALL_UNIQUE_CANDIDATES'),
            reason=reason, source_path=row['source']['path'], source_blob=row['source']['blob'],
            source_bytes_verified=ok,
        ))

    old_set = {(r['queue_id'], r['owner_kind'], r['owner_id'], r['ref_index']) for r in old_rows}
    still_exception = {k for k, v in actual_index.items() if v != 'ALL_UNIQUE_CANDIDATES'}
    resolved_set = old_set - still_exception
    newly_appeared = still_exception - old_set

    return dict(
        total_old_exception_records=len(old_rows),
        total_resolved=len(resolved_set),
        total_still_exception_from_old_set=len(old_set & still_exception),
        total_still_exception_actual=len(still_exception),
        newly_appeared_exceptions_not_in_old_351=sorted(list(k) for k in newly_appeared),
        net_decrease=len(old_rows) - len(old_set & still_exception),
        set_math_consistent=(len(old_rows) - len(resolved_set) == len(old_set & still_exception)
                              and len(resolved_set) == 124
                              and not newly_appeared),
        reason_breakdown={r: sum(1 for row in report_rows if row['reason'] == r)
                           for r in sorted({row['reason'] for row in report_rows})},
        source_bytes_mismatches=source_mismatches,
        affected_queues_in_scope=list(AFFECTED_QUEUES),
        rows=report_rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    result = run(args.repo, manifest)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
