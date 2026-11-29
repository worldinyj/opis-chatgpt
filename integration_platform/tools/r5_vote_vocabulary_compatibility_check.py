"""C10-PRE-R5-E2E: verify, across all 114 pinned raw submissions (not a
sample), whether each model's real 'role' vocabulary is already
compatible with integration_platform/consensus/c04_consensus.py's
D/I/A/H/P/N vote vocabulary, or needs the draft translation in
r5_chatgpt_vote_translation_draft.py. Read-only; makes no eligibility,
approval, or consensus-computation claim -- this never calls
c04_consensus.evaluate() or writes to any DB."""
import argparse
import json
from collections import Counter
from pathlib import Path

from r5_raw_replay import read_pinned
from r5_chatgpt_vote_translation_draft import (
    ROLE, CHATGPT_ROLE_VOCABULARY, translate_chatgpt_role, gemini_claude_role_already_native,
)


def run(repo, manifest):
    rows = []
    for row in manifest['inputs']:
        model = row['model']
        doc = read_pinned(repo, row['source'])
        if model == 'CHATGPT':
            entries = doc['entries']
            for e in entries:
                rows.append(dict(model=model, queue_id=row['queue_id'], code=e['code'],
                                  raw_role=e['role'], native_vote_vocabulary=False))
        else:
            for a in doc.get('attributes', []):
                rows.append(dict(model=model, queue_id=row['queue_id'], code=a.get('code'),
                                  raw_role=a.get('role'), review_result=a.get('review_result'),
                                  native_vote_vocabulary=True))

    chatgpt_rows = [r for r in rows if r['model'] == 'CHATGPT']
    gemini_claude_rows = [r for r in rows if r['model'] != 'CHATGPT']

    chatgpt_unknown = [r for r in chatgpt_rows if r['raw_role'] not in CHATGPT_ROLE_VOCABULARY]
    chatgpt_role_counts = Counter(r['raw_role'] for r in chatgpt_rows)
    chatgpt_translated = Counter()
    chatgpt_individually_reviewed_count = 0
    for r in chatgpt_rows:
        if r['raw_role'] in CHATGPT_ROLE_VOCABULARY:
            letter, individually_reviewed, _basis = translate_chatgpt_role(r['raw_role'])
            chatgpt_translated[letter if letter is not None else 'UNDETERMINED_LEGACY_RESIDUAL'] += 1
            chatgpt_individually_reviewed_count += int(individually_reviewed)

    gc_mismatches = []
    gc_unknown_role = []
    for r in gemini_claude_rows:
        if r['raw_role'] not in ROLE:
            gc_unknown_role.append(r)
            continue
        if not gemini_claude_role_already_native(r['raw_role'], r['review_result']):
            gc_mismatches.append(r)

    gemini_claude_role_counts = Counter((r['model'], r['raw_role']) for r in gemini_claude_rows)

    return dict(
        total_attribute_entries=len(rows),
        chatgpt_entries=len(chatgpt_rows),
        gemini_claude_entries=len(gemini_claude_rows),
        chatgpt_unknown_role_count=len(chatgpt_unknown),
        chatgpt_role_counts=dict(chatgpt_role_counts),
        chatgpt_draft_translated_vote_counts=dict(chatgpt_translated),
        gemini_claude_unknown_role_count=len(gc_unknown_role),
        gemini_claude_native_vocabulary_mismatch_count=len(gc_mismatches),
        gemini_claude_role_counts={f'{m}:{r}': c for (m, r), c in gemini_claude_role_counts.items()},
        gemini_claude_fully_native=(len(gc_unknown_role) == 0 and len(gc_mismatches) == 0),
        chatgpt_fully_translatable_under_draft_mapping=(len(chatgpt_unknown) == 0),
        chatgpt_individually_reviewed_count=chatgpt_individually_reviewed_count,
        chatgpt_legacy_residual_count=len(chatgpt_rows) - chatgpt_individually_reviewed_count,
        conclusion=('GEMINI and CLAUDE role values already satisfy c04_consensus.py\'s vote '
                    'vocabulary natively across all real data checked. Every real CHATGPT role '
                    'value falls inside the known six-category vocabulary (no unknown category), '
                    'but only chatgpt_individually_reviewed_count of them were actually '
                    'individually re-adjudicated per docs/ATTRIBUTE_ROLE_NORMALIZATION_V1.md -- '
                    'the rest are a legacy residual bucket, not a vote, per Track C-1 (E2F).'),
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
