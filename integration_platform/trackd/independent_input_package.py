"""Track D-3: build a per-event INPUT package for a future, separate
independent re-analysis session (ChatGPT re-reading the original PDF
from scratch). Deliberately excludes every existing judgment, fact
extraction, or integrated result -- the whole point of an independent
re-analysis is that the analyst forms their own view of the original
PDF, not a view mediated by a prior pass (whether their own prior pass,
Gemini's, or Claude's).

Excluded by construction, never included in the package:
  - metadata.yaml's 'analysis' block (ChatGPT's own prior
    candidate/additional/insufficient attribute lists and approval
    state)
  - cases/<event>/report.md (a full prior "안전문화 관점 분석" writeup,
    itself an analysis product, not raw source material)
  - cases/<event>/review.md, review_package/* (ChatGPT's prior
    role/rationale/consensus judgments)
  - gemini/claude's review.json (the other two models' independent
    judgments -- this package must stay model-agnostic and
    pre-judgment)
  - media/fact_ledger.json, media/learning_ledger.json (a prior
    fact-extraction layer, itself a reading of the PDF, not the PDF)

Included: only identity/provenance (event id, date, plant, title, the
PDF's own sha256/page_count so the analyst can self-verify they are
reading the correct file), the 10-principle/40-attribute standard
definitions, and a reference to the common prompt. The actual case
substance must come from the analyst's own reading of the original PDF,
located via the sha256/page_count identity -- this package carries no
text derived from the PDF's content at all.
"""
import argparse
import json
from pathlib import Path

from event_registry import by_queue_id

REPO_ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_KEYS = {
    'analysis', 'candidate_attributes', 'additional_review_attributes',
    'insufficient_or_low_relevance_attributes', 'approved_attributes', 'qc_score',
    'role', 'review_result', 'rationale', 'source_refs', 'fact_ids', 'learning_ids',
    'expert_status', 'expert_decision',
}


def _safety_culture_standard():
    data = json.loads((REPO_ROOT / 'standards/safety_culture_40.json').read_text(encoding='utf-8'))
    return dict(standard_version=data['standard_version'], source=data.get('source'),
                principles=[dict(code=p['code'], english=p.get('english'), definition=p['definition'],
                                  attributes=[dict(code=a['code'], name=a['name'], definition=a['definition'])
                                              for a in p['attributes']])
                            for p in data['principles']])


def build(queue_id):
    e = by_queue_id(queue_id)
    meta = e['metadata'] or {}
    source = meta.get('source', {})
    plant = meta.get('plant', {})

    package = dict(
        package_version='1.0',
        purpose='INDEPENDENT_REANALYSIS_INPUT_NO_PRIOR_JUDGMENT_INCLUDED',
        queue_id=queue_id,
        event_identity=dict(
            event_id=meta.get('event_id'), title=meta.get('title'),
            event_date=meta.get('event_date'), report_number=meta.get('report_number'),
            report_date=meta.get('report_date'), plant=dict(site=plant.get('site'), unit=plant.get('unit')),
            event_classification=meta.get('event_classification'), operating_mode=meta.get('operating_mode'),
        ),
        original_pdf_identity=dict(
            sha256=source.get('sha256'), page_count=source.get('page_count'),
            source_size_bytes=source.get('source_size_bytes'),
            instruction='Obtain and open the ORIGINAL PDF locally (not committed to this repository); '
                        'verify its SHA-256 and page count match the values above (see '
                        'integration_platform/trackd/pdf_identity_check.py) before using it as the '
                        'analysis source. Do not proceed if identity cannot be verified.',
        ),
        standard=_safety_culture_standard(),
        prompt_reference=dict(
            common_prompt='prompts/independent_ai_review_v1.0.md',
            chatgpt_specific_draft='integration_platform/trackd/prompts/chatgpt_independent_reanalysis_v1.0.md',
        ),
        excluded_by_design=[
            "metadata.yaml 'analysis' block (prior candidate/additional/insufficient attribute lists)",
            'cases/<event>/report.md (prior analysis writeup)',
            'cases/<event>/review.md, review_package/* (prior ChatGPT judgments)',
            "gemini/claude review.json (other models' independent judgments)",
            'media/fact_ledger.json, media/learning_ledger.json (prior fact-extraction layer)',
        ],
    )
    _assert_no_forbidden_content(package)
    return package


def _assert_no_forbidden_content(obj, path=''):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN_KEYS:
                raise AssertionError(f'forbidden key present in package: {path}.{k}')
            _assert_no_forbidden_content(v, f'{path}.{k}')
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            _assert_no_forbidden_content(v, f'{path}[{i}]')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queue_id')
    args = parser.parse_args()
    print(json.dumps(build(args.queue_id), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
