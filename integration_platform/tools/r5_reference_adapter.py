"""Read-only model adapter and explicit locator overlay; no approval."""
from copy import deepcopy
from r5_page_resolver import build_index, resolve_review, positive_int


def adapt(model, document):
    if model not in ('CHATGPT', 'GEMINI', 'CLAUDE'):
        raise ValueError('unknown model')
    doc = deepcopy(document)
    if model != 'CHATGPT':
        if not isinstance(doc['facts'], list) or not isinstance(doc['attributes'], list):
            raise ValueError('invalid review groups')
        return doc
    entries = doc['entries']
    if len(entries) != 40 or len({e['code'] for e in entries}) != 40:
        raise ValueError('expected 40 distinct normalized attributes')
    return dict(queue_id=doc['queue_id'], event_id=doc['event_id'],
                source=dict(sha256=doc.get('provenance', {}).get('source_sha256')),
                facts=[], attributes=[dict(code=e['code'], source_refs=deepcopy((e.get('evidence') or {}).get('source_refs', []))) for e in entries])


def key(row):
    return (row['owner_kind'], row['owner_id'], row['ref_index'])


def resolve_model(model, base, supplement, document, locator_rows=()):
    review = adapt(model, document)
    result = resolve_review(base, supplement, review)
    refs = {key(r): r for r in result['refs']}
    seen = set()
    for row in locator_rows:
        k = key(row)
        if model != 'CLAUDE' or row['queue_id'] != base['queue_id'] or row['source_sha256'] != base['source_sha256'] or k not in refs or k in seen:
            raise ValueError('locator overlay identity mismatch')
        seen.add(k)
        ref = refs[k]
        if ref['status'] == 'ALL_UNIQUE_CANDIDATES' or row['original_section'] != ref['section'] or row['original_printed_pages'] != ref['original_printed_pages']:
            raise ValueError('locator overlay source mismatch')
        pages = row['locator_candidate_pages']
        if not pages or any(not positive_int(p) or p > base['physical_pages'] for p in pages):
            raise ValueError('invalid locator pages')
        if row.get('decision') is not None or row.get('eligible') is not False or row.get('semantic_verified') is not False:
            raise ValueError('unexpected locator decision')
        if row['status'] not in ('SECTION_LOCATOR_CANDIDATE', 'LEGACY_PHYSICAL_ORDINAL_CANDIDATE', 'BROAD_SECTION_CANDIDATE_REVIEW_REQUIRED', 'AMBIGUOUS_SECTION_REVIEW_REQUIRED'):
            raise ValueError('unknown locator status')
        ref['manual_locator_candidate'] = deepcopy(row)
    result['model'] = model
    result['locator_overlay_count'] = len(seen)
    return result
