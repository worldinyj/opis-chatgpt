"""Read-only R5 neutral page candidate resolver; no eligibility decisions."""
from collections import defaultdict
from copy import deepcopy
import argparse
import json
from pathlib import Path


def positive_int(value):
    return type(value) is int and value > 0


def build_index(base, supplement):
    for key in ('queue_id', 'event_id', 'source_sha256', 'physical_pages'):
        if base[key] != supplement[key]:
            raise ValueError('overlay identity mismatch: ' + key)
    total = base['physical_pages']
    labels = {p['physical_page']: deepcopy(p) for p in base['page_labels']}
    if not positive_int(total) or len(labels) != len(base['page_labels']) or set(labels) != set(range(1, total + 1)):
        raise ValueError('invalid physical page grid')
    numeric, forms = defaultdict(list), defaultdict(list)
    seen = set()
    for p in supplement['patches']:
        n = p['physical_page']
        if not positive_int(n) or n not in labels or n in seen or labels[n]['printed_page'] is not None:
            raise ValueError('invalid overlay patch')
        seen.add(n)
        if p['scheme'] == 'REPORT_NUMERIC_FOOTER':
            if not positive_int(p['printed_page']):
                raise ValueError('invalid numeric label')
            labels[n].update(printed_page=p['printed_page'], method=p['method'])
        elif p['scheme'] == 'LEGACY_FORM_FRACTION':
            if p['printed_page'] is not None or not positive_int(p['form_page']) or not positive_int(p['form_total']) or p['form_page'] > p['form_total']:
                raise ValueError('invalid form label')
            forms[p['form_page']].append({'physical_page': n, 'label': p['label_raw'], 'scheme': p['scheme']})
        elif p['scheme'] is not None or p['printed_page'] is not None:
            raise ValueError('unsupported overlay scheme')
    sections = {p['physical_page']: p for p in supplement['duplicate_section_observations']}
    if len(sections) != len(supplement['duplicate_section_observations']):
        raise ValueError('duplicate section locator')
    for n, p in sections.items():
        if n not in labels or labels[n]['printed_page'] != p['printed_page']:
            raise ValueError('section locator mismatch')
    for n, p in sorted(labels.items()):
        v = p['printed_page']
        if v is None:
            continue
        if not positive_int(v):
            raise ValueError('invalid observed label')
        numeric[v].append({'physical_page': n, 'method': p['method'], 'section': sections.get(n, {}).get('section')})
    return dict(numeric), dict(forms)


def resolve_reference(index, source):
    numeric, forms = index
    raw = source.get('printed_pages')
    pages = [] if raw is None else raw
    if not isinstance(pages, list):
        raise ValueError('printed_pages must be list or null')
    items = []
    for n in pages:
        candidates = numeric.get(n, []) if positive_int(n) else []
        form_candidates = forms.get(n, []) if positive_int(n) else []
        if not positive_int(n): status = 'INVALID_PRINTED_LABEL'
        elif len(candidates) > 1: status = 'AMBIGUOUS_NUMERIC_LABEL'
        elif len(candidates) == 1: status = 'UNIQUE_NUMERIC_CANDIDATE'
        elif form_candidates: status = 'FORM_SCOPE_REQUIRED'
        elif not numeric: status = 'NO_NUMERIC_LABELS_IN_REPORT'
        elif n > max(numeric): status = 'ABOVE_OBSERVED_NUMERIC_MAX'
        else: status = 'NUMERIC_LABEL_NOT_OBSERVED'
        items.append(dict(printed_page=n, status=status, candidates=deepcopy(candidates), form_candidates=deepcopy(form_candidates)))
    unique = bool(items) and all(i['status'] == 'UNIQUE_NUMERIC_CANDIDATE' for i in items)
    return dict(section=source.get('section'), original_printed_pages=deepcopy(raw), original_pdf_pages=deepcopy(source.get('pdf_pages')), items=items, status='ALL_UNIQUE_CANDIDATES' if unique else 'MANUAL_REVIEW_REQUIRED' if items else 'NO_PRINTED_PAGE_DECLARED', proposed_pdf_pages=[i['candidates'][0]['physical_page'] for i in items] if unique else [], semantic_verified=False)


def resolve_review(base, supplement, review):
    for key in ('queue_id', 'event_id'):
        if review[key] != base[key]:
            raise ValueError('review identity mismatch: ' + key)
    declared = review.get('source', {}).get('sha256')
    if declared is not None and declared != base['source_sha256']:
        raise ValueError('declared source hash mismatch')
    declared_pages = review.get('source', {}).get('pdf_page_count')
    if declared_pages is not None and declared_pages != base['physical_pages']:
        raise ValueError('declared page count mismatch')
    index = build_index(base, supplement)
    refs = []
    seen = set()
    for kind, group, key in [('FACT', 'facts', 'id'), ('ATTRIBUTE', 'attributes', 'code')]:
        for owner in review[group]:
            locator = (kind, owner[key])
            if locator in seen:
                raise ValueError('duplicate owner locator')
            seen.add(locator)
            for i, source in enumerate(owner.get('source_refs', [])):
                refs.append(dict(owner_kind=kind, owner_id=owner[key], ref_index=i, **resolve_reference(index, source)))
    return dict(queue_id=base['queue_id'], event_id=base['event_id'], neutral_sha256=base['source_sha256'], refs=refs, historical_input_verified=False, eligible=False, approved=False, can_ship=False, actual_data_import=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'supplement', 'review'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    base, supplement, review = [json.loads(p.read_text(encoding='utf-8')) for p in (args.base, args.supplement, args.review)]
    queue = review['queue_id']
    def select(doc):
        rows = [r for r in doc['records'] if r['queue_id'] == queue]
        if len(rows) != 1:
            raise ValueError('queue must occur exactly once')
        return rows[0]
    print(json.dumps(resolve_review(select(base), select(supplement), review), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
