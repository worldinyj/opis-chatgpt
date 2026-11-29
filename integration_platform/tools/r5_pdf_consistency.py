"""C10-PRE-R5-E2D: pdf_pages self-consistency check, kept strictly
independent of printed-page-to-census resolution (r5_page_resolver).

Two different questions, deliberately not merged into one status:
  1. Does a declared printed page resolve to exactly one physical page in
     the neutral census? -- r5_page_resolver.resolve_reference ('status').
  2. Does the model's own self-declared pdf_pages agree with that
     resolved physical page? -- this module (classify_pdf_consistency).

A reference can only be checked for (2) once (1) is settled (status ==
ALL_UNIQUE_CANDIDATES); otherwise there is no established "expected"
physical page to compare against, and the result is UNVERIFIABLE, not a
guessed MATCH/MISMATCH. A plain page-number difference is never auto-
confirmed as an error: a declared pdf_pages set that is a superset of the
expected page (e.g. it also cites a preceding summary page) still counts
as MATCH; only a partial or zero overlap is flagged (AMBIGUOUS/MISMATCH)
for human review, never auto-adjudicated here.

Statuses: MATCH, MISMATCH, AMBIGUOUS, NOT_DECLARED, NOT_APPLICABLE,
UNVERIFIABLE. No status implies eligibility, approval, or semantic
correctness.
"""

STATUSES = ('MATCH', 'MISMATCH', 'AMBIGUOUS', 'NOT_DECLARED', 'NOT_APPLICABLE', 'UNVERIFIABLE')


def classify_pdf_consistency(ref, has_pdf_pages_field, pdf_pages_declared):
    """ref: a single entry from r5_page_resolver.resolve_review()['refs']
    (has 'status' and 'items', each item carrying 'candidates'). Read-only;
    returns a dict, never mutates ref. Makes no eligibility/approval claim."""
    if not has_pdf_pages_field:
        return dict(status='NOT_APPLICABLE', reason='model schema has no pdf_pages key for this reference',
                    expected_physical_pages=[], declared_pdf_pages=[], extra_declared_pages=[], missing_physical_pages=[])

    declared = set(pdf_pages_declared or [])

    if ref['status'] != 'ALL_UNIQUE_CANDIDATES':
        return dict(status='UNVERIFIABLE',
                    reason=f"printed-page resolution is {ref['status']}; no settled expected physical page to compare against",
                    expected_physical_pages=[], declared_pdf_pages=sorted(declared), extra_declared_pages=[], missing_physical_pages=[])

    expected = {item['candidates'][0]['physical_page'] for item in ref['items']}

    if not declared:
        return dict(status='NOT_DECLARED', reason='pdf_pages is empty/null for this reference',
                    expected_physical_pages=sorted(expected), declared_pdf_pages=[], extra_declared_pages=[], missing_physical_pages=sorted(expected))

    if expected <= declared:
        return dict(status='MATCH', reason='every resolved physical page is present in declared pdf_pages (extra declared pages allowed)',
                    expected_physical_pages=sorted(expected), declared_pdf_pages=sorted(declared),
                    extra_declared_pages=sorted(declared - expected), missing_physical_pages=[])

    overlap = expected & declared
    if overlap:
        return dict(status='AMBIGUOUS', reason='partial overlap between resolved physical pages and declared pdf_pages',
                    expected_physical_pages=sorted(expected), declared_pdf_pages=sorted(declared),
                    extra_declared_pages=sorted(declared - expected), missing_physical_pages=sorted(expected - declared))

    return dict(status='MISMATCH', reason='zero overlap between resolved physical pages and declared pdf_pages',
                expected_physical_pages=sorted(expected), declared_pdf_pages=sorted(declared),
                extra_declared_pages=sorted(declared - expected), missing_physical_pages=sorted(expected - declared))


def pdf_pages_field_present(source):
    """Schema-presence check, independent of whether the value is populated.
    Observed to always be True across the current 114-case corpus for all
    three models; kept as a real check (not hardcoded True) because a
    future model/schema may legitimately lack the field."""
    return isinstance(source, dict) and 'pdf_pages' in source


def resolve_review_with_pdf_consistency(base, supplement, review):
    """Same traversal as r5_page_resolver.resolve_review, but each ref also
    carries an independent 'pdf_consistency' sub-result. Read-only; does
    not alter printed-page resolution in any way -- the two checks run
    side by side, never merged into one status, per E2C/E2D scope split."""
    from r5_page_resolver import build_index, resolve_reference

    for key in ('queue_id', 'event_id'):
        if review[key] != base[key]:
            raise ValueError('review identity mismatch: ' + key)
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
                ref = dict(owner_kind=kind, owner_id=owner[key], ref_index=i, **resolve_reference(index, source))
                has_field = pdf_pages_field_present(source)
                ref['pdf_consistency'] = classify_pdf_consistency(ref, has_field, source.get('pdf_pages'))
                refs.append(ref)
    return dict(queue_id=base['queue_id'], event_id=base['event_id'], neutral_sha256=base['source_sha256'],
                refs=refs, historical_input_verified=False, eligible=False, approved=False,
                can_ship=False, actual_data_import=False)
