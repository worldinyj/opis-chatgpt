"""C10-PRE-R5-E2D: apply the independent pdf_pages self-consistency check
(r5_pdf_consistency) across all 114 pinned raw submissions / 4,635
references, and cross-tabulate the result against the printed-page
resolution status already established in E2B/E2C. Read-only; makes no
eligibility, approval, or semantic-correctness determination."""
import argparse
import json
from collections import Counter
from pathlib import Path

from r5_raw_replay import read_pinned
from r5_reference_adapter import adapt
from r5_pdf_consistency import resolve_review_with_pdf_consistency, STATUSES


def run(repo, manifest):
    docs = {k: read_pinned(repo, p) for k, p in manifest['pins'].items()}
    base_rows = {r['queue_id']: r for r in docs['base']['records']}
    supp_rows = {r['queue_id']: r for r in docs['supplement']['records']}

    all_refs = []
    for row in manifest['inputs']:
        qid, model = row['queue_id'], row['model']
        doc = read_pinned(repo, row['source'])
        review = adapt(model, doc)
        result = resolve_review_with_pdf_consistency(base_rows[qid], supp_rows[qid], review)
        for ref in result['refs']:
            all_refs.append(dict(model=model, queue_id=qid, **ref))

    by_status = Counter(r['pdf_consistency']['status'] for r in all_refs)
    by_model_status = {}
    for r in all_refs:
        by_model_status.setdefault(r['model'], Counter())[r['pdf_consistency']['status']] += 1

    assert set(by_status) <= set(STATUSES), 'unknown pdf_consistency status produced'

    return dict(
        total_refs=len(all_refs),
        cases=114,
        pdf_consistency_counts=dict(by_status),
        pdf_consistency_counts_by_model={m: dict(c) for m, c in by_model_status.items()},
        approved=False, eligible=False, can_ship=False, actual_data_import=False,
        refs=all_refs,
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
