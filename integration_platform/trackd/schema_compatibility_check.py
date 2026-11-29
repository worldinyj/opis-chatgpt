"""Track D-5: validate a CANDIDATE new independent-analysis review.json
(the output of a future, separate re-analysis session) against the
already-existing standards/independent_ai_review_v1.schema.json --
the same schema Gemini/Claude's native output already conforms to.
Reuses jsonschema (already a project dependency) rather than
hand-rolling validation logic.

standards/independent_ai_review_v1.schema.json's model.provider enum was
extended this session (GEMINI, CLAUDE -> + CHATGPT) -- a backward-
compatible, additive change; every file that validated under the old
enum still validates. This module does not fabricate or guess a review;
it only checks the SHAPE of a file someone else produced.
"""
import argparse
import json
from pathlib import Path

import jsonschema

from event_registry import events

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / 'standards/independent_ai_review_v1.schema.json'

VALID_QUEUE_IDS = {e['queue_id'] for e in events()}


def _schema():
    return json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))


def check(document):
    """Returns dict(valid: bool, errors: [str, ...]). Never raises on an
    invalid document -- a schema violation is exactly what this tool
    exists to report, not an exceptional condition."""
    errors = []
    validator = jsonschema.Draft202012Validator(_schema())
    for err in sorted(validator.iter_errors(document), key=lambda e: list(e.path)):
        errors.append(f"{'/'.join(map(str, err.path)) or '(root)'}: {err.message}")

    if isinstance(document, dict):
        qid = document.get('queue_id')
        if qid is not None and qid not in VALID_QUEUE_IDS:
            errors.append(f'queue_id/: {qid!r} is not one of the 38 known real events')

        # The schema's per-item 'code' enum restricts each value to the
        # known 40 codes but, like plain JSON Schema in general, cannot
        # express "no two array items share a value" -- checked here.
        attributes = document.get('attributes')
        if isinstance(attributes, list):
            codes = [a.get('code') for a in attributes if isinstance(a, dict)]
            dupes = sorted({c for c in codes if c and codes.count(c) > 1})
            if dupes:
                errors.append(f'attributes/: duplicate attribute code(s): {dupes}')

    return dict(valid=not errors, errors=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review_json_path', type=Path)
    args = parser.parse_args()
    document = json.loads(args.review_json_path.read_text(encoding='utf-8'))
    result = check(document)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['valid'] else 1)


if __name__ == '__main__':
    main()
