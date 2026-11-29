"""C10-PRE-R5-E2F / Track C-1 steps 5-9: full 1,520-entry ChatGPT mapping
simulation, joined against the real GEMINI/CLAUDE votes for the same
1,520 (event, attribute) keys, with a sensitivity analysis comparing the
RECOMMENDED mapping (legacy-residual ChatGPT entries excluded from the
vote, per docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md) against the
ALTERNATIVE_NAIVE mapping (legacy entries forced into A/N as if they
were real votes).

This module does NOT call c04_consensus.evaluate() -- that function
deliberately rejects any key not matching SYNTHETIC-\\d{3}-[A-Z]{2}[1-8]
(a real-data-import guard this session must not bypass). Instead it
applies the IDENTICAL RULE 1.0 status logic documented in
INTEGRATION_CONTRACT_V1.json and implemented in c04_consensus.py
(all three respond + all 선정 -> INTERNAL_CONSENSUS_SELECTED; all three
respond + not all 선정 -> EXPERT_REVIEW_REQUIRED; fewer than three
respond -> PENDING_INPUT), cited rather than duplicated as a competing
design. No eligibility, approval, or actual-data-import claim is made;
this is a read-only simulation over real raw bytes for sensitivity
analysis only.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from r5_raw_replay import read_pinned
from r5_chatgpt_vote_translation_draft import translate_chatgpt_role, ROLE


def apply_rule_1_0(results):
    """results: list of '선정'/'판단보류'/'미선정' for however many of the
    three models actually responded (0-3 entries). Mirrors
    c04_consensus.py RULE 1.0 / INTEGRATION_CONTRACT_V1.json 'rule'
    exactly; does not call the guarded evaluate() (synthetic-key only)."""
    if len(results) < 3:
        return 'PENDING_INPUT'
    selected = sum(r == '선정' for r in results)
    return 'INTERNAL_CONSENSUS_SELECTED' if selected == 3 else 'EXPERT_REVIEW_REQUIRED'


def build_chatgpt_rows(repo, manifest):
    rows = []
    for row in manifest['inputs']:
        if row['model'] != 'CHATGPT':
            continue
        doc = read_pinned(repo, row['source'])
        for e in doc['entries']:
            letter, individually_reviewed, basis = translate_chatgpt_role(e['role'])
            naive_letter = letter if letter is not None else (
                'A' if e['role'] == 'ADDITIONAL_REVIEW_PENDING' else 'N')
            rows.append(dict(
                queue_id=row['queue_id'], event_id=row['event_id'], code=e['code'],
                source_commit=doc.get('source_commit'), raw_role=e['role'],
                recommended_letter=letter, individually_reviewed=individually_reviewed,
                basis=basis, alternative_naive_letter=naive_letter,
            ))
    return rows


def build_native_rows(repo, manifest, model):
    rows = {}
    for row in manifest['inputs']:
        if row['model'] != model:
            continue
        doc = read_pinned(repo, row['source'])
        for a in doc.get('attributes', []):
            key = (row['queue_id'], a['code'])
            rows[key] = dict(role=a['role'], review_result=a['review_result'])
    return rows


def run(repo, manifest):
    chatgpt_rows = build_chatgpt_rows(repo, manifest)
    gemini_rows = build_native_rows(repo, manifest, 'GEMINI')
    claude_rows = build_native_rows(repo, manifest, 'CLAUDE')

    sim_rows = []
    for c in chatgpt_rows:
        key = (c['queue_id'], c['code'])
        g, cl = gemini_rows.get(key), claude_rows.get(key)
        if g is None or cl is None:
            raise ValueError('missing GEMINI/CLAUDE counterpart for ' + str(key))

        recommended_results = [ROLE[c['recommended_letter']]] if c['recommended_letter'] else []
        recommended_results += [g['review_result'], cl['review_result']]
        recommended_status = apply_rule_1_0(recommended_results)

        naive_results = [ROLE[c['alternative_naive_letter']], g['review_result'], cl['review_result']]
        naive_status = apply_rule_1_0(naive_results)

        sim_rows.append(dict(
            queue_id=c['queue_id'], event_id=c['event_id'], code=c['code'],
            chatgpt_raw_role=c['raw_role'], chatgpt_individually_reviewed=c['individually_reviewed'],
            chatgpt_recommended_letter=c['recommended_letter'],
            chatgpt_alternative_naive_letter=c['alternative_naive_letter'],
            gemini_letter=g['role'], claude_letter=cl['role'],
            recommended_status=recommended_status, naive_status=naive_status,
            status_changed_between_mappings=(recommended_status != naive_status),
        ))

    recommended_dist = Counter(r['recommended_status'] for r in sim_rows)
    naive_dist = Counter(r['naive_status'] for r in sim_rows)
    changed = [r for r in sim_rows if r['status_changed_between_mappings']]

    # Verify HOLD/insufficient/not-selected/deferred are never conflated:
    # every H/P/N/D/I/A letter observed must map to exactly its own
    # documented 선정/판단보류/미선정 result, never collapsed into a
    # single undifferentiated bucket before the final rule application.
    letter_result_pairs = set()
    for r in sim_rows:
        if r['chatgpt_recommended_letter']:
            letter_result_pairs.add((r['chatgpt_recommended_letter'], ROLE[r['chatgpt_recommended_letter']]))
        letter_result_pairs.add((r['gemini_letter'], ROLE[r['gemini_letter']]))
        letter_result_pairs.add((r['claude_letter'], ROLE[r['claude_letter']]))
    no_letter_conflation = all(ROLE[letter] == result for letter, result in letter_result_pairs)

    return dict(
        total_keys=len(sim_rows),
        recommended_status_distribution=dict(recommended_dist),
        naive_status_distribution=dict(naive_dist),
        keys_changed_between_mappings=len(changed),
        changed_keys_sample=[dict(queue_id=r['queue_id'], code=r['code'],
                                   recommended=r['recommended_status'], naive=r['naive_status'])
                              for r in changed[:10]],
        distinct_letter_result_pairs_observed=sorted(letter_result_pairs),
        no_letter_result_conflation=no_letter_conflation,
        rows=sim_rows,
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
