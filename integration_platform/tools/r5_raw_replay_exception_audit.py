"""Read-only audit: recompute per-model/per-queue reference status from the
actual pinned raw JSON corpus (via r5_raw_replay/r5_reference_adapter) and
compare against the C10-PRE-R5-D CROSS_MODEL_PAGE_CONSISTENCY_SUMMARY_V1
exception counts. Reports where they agree and where they diverge. Makes no
eligibility, approval, or correctness determination; structural only."""
import argparse
import json
from collections import Counter
from pathlib import Path

from r5_raw_replay import read_pinned
from r5_reference_adapter import resolve_model

PRIOR_SUMMARY = 'integration_platform/acceptance/c10_pre_r5/CROSS_MODEL_PAGE_CONSISTENCY_SUMMARY_V1.json'


def compute_actual(repo, manifest):
    docs = {k: read_pinned(repo, p) for k, p in manifest['pins'].items()}
    base_rows = {r['queue_id']: r for r in docs['base']['records']}
    supp_rows = {r['queue_id']: r for r in docs['supplement']['records']}
    loc_rows = docs['claude_locator']['records']

    by_model = Counter()
    by_model_queue_exceptions = {}
    by_model_queue_refs = {}
    for row in manifest['inputs']:
        model, qid = row['model'], row['queue_id']
        doc = read_pinned(repo, row['source'])
        base, supp = base_rows[qid], supp_rows[qid]
        overlays = [x for x in loc_rows if x['queue_id'] == qid] if model == 'CLAUDE' else []
        result = resolve_model(model, base, supp, doc, overlays)
        refs = result['refs']
        exc = sum(1 for r in refs if r['status'] != 'ALL_UNIQUE_CANDIDATES')
        by_model[model] += exc
        by_model_queue_exceptions[(model, qid)] = exc
        by_model_queue_refs[(model, qid)] = len(refs)
    return by_model, by_model_queue_exceptions, by_model_queue_refs


def reconcile(repo, manifest):
    actual_total, actual_q_exc, actual_q_refs = compute_actual(repo, manifest)
    prior = json.loads((repo / PRIOR_SUMMARY).read_text(encoding='utf-8'))
    prior_q_exc = {(q['model'], q['queue_id']): q['exceptions'] for q in prior['exception_queues']}
    prior_total = {m: v['exceptions'] for m, v in prior['models'].items()}

    comparable_keys = {k for k in actual_q_exc if k[0] in ('CHATGPT', 'GEMINI')}
    all_keys = sorted(comparable_keys | set(prior_q_exc))
    mismatches = []
    for k in all_keys:
        a, p = actual_q_exc.get(k, 0), prior_q_exc.get(k, 0)
        if a != p:
            mismatches.append(dict(model=k[0], queue_id=k[1], prior_exceptions=p,
                                    actual_exceptions=a, total_refs=actual_q_refs.get(k)))

    return dict(
        actual_exceptions_by_model=dict(actual_total),
        prior_exceptions_by_model=prior_total,
        actual_total=sum(actual_total.values()),
        prior_total=sum(prior_total.values()),
        mismatched_queue_count=len(mismatches),
        mismatches=mismatches,
        note='CLAUDE is excluded from this comparison: C10-PRE-R5-D only crosschecked '
             'CHATGPT and GEMINI (76 of 114 cases); CLAUDE exceptions are tracked '
             'separately as locator overlays.',
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    print(json.dumps(reconcile(args.repo, manifest), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
