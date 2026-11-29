"""C10-PRE-R5-E2D step 8/9: cross-check the GEMINI 124-resolved / 227-still
sets (E2C, printed-page-resolution dimension) against the new pdf_pages
self-consistency dimension (this phase), and verify the two old categories
partition cleanly into the three reachable new buckets with no double
counting and no reference left unclassified."""
import argparse
import json
from pathlib import Path

from r5_gemini_exception_delta_audit import load_old_exceptions
from r5_pdf_consistency_corpus_run import run as run_corpus


def run(repo, manifest):
    corpus = run_corpus(repo, manifest)
    gemini_refs = {(r['queue_id'], r['owner_kind'], r['owner_id'], r['ref_index']): r
                   for r in corpus['refs'] if r['model'] == 'GEMINI'}

    old_rows = load_old_exceptions(repo)
    old_keys = {(r['queue_id'], r['owner_kind'], r['owner_id'], r['ref_index']) for r in old_rows}

    rows = []
    for key in old_keys:
        ref = gemini_refs.get(key)
        if ref is None:
            raise ValueError('old exception key not found in corpus run: ' + str(key))
        rows.append(dict(
            queue_id=key[0], owner_kind=key[1], owner_id=key[2], ref_index=key[3],
            printed_page_status=ref['status'],
            pdf_consistency_status=ref['pdf_consistency']['status'],
            pdf_consistency_reason=ref['pdf_consistency']['reason'],
            match_quality=ref['pdf_consistency']['match_quality'],
            extra_page_count=ref['pdf_consistency']['extra_page_count'],
            extra_page_ratio=ref['pdf_consistency']['extra_page_ratio'],
            broad_citation_candidate=ref['pdf_consistency']['broad_citation_candidate'],
        ))

    bucket_counts = {}
    for row in rows:
        k = row['pdf_consistency_status']
        bucket_counts[k] = bucket_counts.get(k, 0) + 1

    total_in_old_351 = len(old_keys)
    partitioned_total = sum(bucket_counts.values())
    no_double_counting = partitioned_total == total_in_old_351 == len(rows)
    no_unclassified = set(bucket_counts) <= {'MATCH', 'NOT_DECLARED', 'UNVERIFIABLE'}

    all_gemini_mismatch_or_ambiguous = [k for k, r in gemini_refs.items()
                                         if r['pdf_consistency']['status'] in ('MISMATCH', 'AMBIGUOUS')]

    return dict(
        total_old_351=total_in_old_351,
        partition_bucket_counts=bucket_counts,
        partitioned_total=partitioned_total,
        no_double_counting=no_double_counting,
        no_unclassified_reference=no_unclassified,
        corpus_wide_gemini_mismatch_or_ambiguous_count=len(all_gemini_mismatch_or_ambiguous),
        corpus_wide_gemini_mismatch_or_ambiguous_keys=sorted(list(k) for k in all_gemini_mismatch_or_ambiguous),
        rows=rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
    print(json.dumps(run(args.repo, manifest), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
