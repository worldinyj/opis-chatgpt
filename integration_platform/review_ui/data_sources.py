"""Read-only data loaders for the review UI (Track C-1/C-2/C-3/C-4).

Everything here READS the already-committed, already-verified R5 pinned
manifest and the repository's own files (metadata.yaml, standards/
safety_culture_40.json). Nothing here writes to c02_sqlite.py's synthetic
consensus DB, and nothing here treats a result as approved -- the
ChatGPT letter shown for the 297 core-author-reviewed attributes is the
provisional technical mapping adopted 2026-11-30 (not an expert's final
decision); the 1,223 legacy-residual attributes are always shown as
UNDETERMINED / PENDING_INPUT, never guessed as A or N.
"""
import json
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'

_TOOLS_DIR = REPO_ROOT / 'integration_platform/tools'
if str(_TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(_TOOLS_DIR))

from r5_raw_replay import read_pinned  # noqa: E402
from r5_chatgpt_vote_translation_draft import translate_chatgpt_role, ROLE  # noqa: E402
from r5_page_resolver import build_index, resolve_reference  # noqa: E402

_manifest_cache = None
_standard_cache = None
_census_index_cache = {}


def manifest():
    global _manifest_cache
    if _manifest_cache is None:
        _manifest_cache = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
    return _manifest_cache


def standard_attributes():
    """code -> dict(name, definition, principle_code, principle_name, principle_definition)."""
    global _standard_cache
    if _standard_cache is None:
        data = json.loads((REPO_ROOT / 'standards/safety_culture_40.json').read_text(encoding='utf-8'))
        out = {}
        for p in data['principles']:
            for a in p['attributes']:
                out[a['code']] = dict(
                    name=a['name'], definition=a['definition'],
                    principle_code=p['code'], principle_name=p.get('english', p['code']),
                    principle_definition=p['definition'],
                )
        _standard_cache = out
    return _standard_cache


def _source_rows_by_model_queue():
    rows = {}
    for row in manifest()['inputs']:
        rows[(row['model'], row['queue_id'])] = row
    return rows


def _metadata_path_for_chatgpt_source(source_path):
    # 'cases/2025/250112W2/review_package/ATTRIBUTE_ROLES_V1.json' -> 'cases/2025/250112W2/metadata.yaml'
    parts = Path(source_path).parts
    idx = parts.index('review_package')
    return REPO_ROOT.joinpath(*parts[:idx], 'metadata.yaml')


def event_list():
    """One row per of the 38 real events: identity + plant/date/title +
    per-model analysis-completeness counts. Read-only; no DB involved."""
    by_key = _source_rows_by_model_queue()
    queue_ids = sorted({qid for (_m, qid) in by_key})
    out = []
    for qid in queue_ids:
        chatgpt_row = by_key[('CHATGPT', qid)]
        meta_path = _metadata_path_for_chatgpt_source(chatgpt_row['source']['path'])
        meta = yaml.safe_load(meta_path.read_text(encoding='utf-8')) if meta_path.is_file() else {}
        plant = meta.get('plant', {})
        source = meta.get('source', {})

        doc = read_pinned(REPO_ROOT, chatgpt_row['source'])
        chatgpt_entries = doc['entries']
        chatgpt_reviewed = sum(1 for e in chatgpt_entries
                                if translate_chatgpt_role(e['role'])[1])

        out.append(dict(
            queue_id=qid, event_id=chatgpt_row['event_id'],
            title=meta.get('title', '(제목 없음)'),
            event_date=meta.get('event_date'), plant_site=plant.get('site'), plant_unit=plant.get('unit'),
            pdf_sha256=source.get('sha256'), pdf_page_count=source.get('page_count'),
            pdf_available=bool(source.get('sha256') and source.get('page_count')),
            chatgpt_reviewed=chatgpt_reviewed, chatgpt_total=len(chatgpt_entries),
            chatgpt_legacy_pending=len(chatgpt_entries) - chatgpt_reviewed,
            gemini_reviewed=40, claude_reviewed=40,
            expert_review_progress=0,  # no drafts yet in this read-only pass; see draft_store for real counts
        ))
    return out


def _census_index(queue_id):
    """Cached (numeric, forms) index for one event, built from the same
    pinned NEUTRAL_PAGE_LABEL_CENSUS/SUPPLEMENT used throughout R5 (E2B-E2D).
    Reused here only to resolve a printed-page reference to a physical
    page for linking -- never to decide semantic correctness."""
    if queue_id not in _census_index_cache:
        pins = manifest()['pins']
        base_row = next(r for r in read_pinned(REPO_ROOT, pins['base'])['records'] if r['queue_id'] == queue_id)
        supp_row = next(r for r in read_pinned(REPO_ROOT, pins['supplement'])['records'] if r['queue_id'] == queue_id)
        _census_index_cache[queue_id] = build_index(base_row, supp_row)
    return _census_index_cache[queue_id]


def _annotate_source_refs(queue_id, source_refs):
    """Attach a locator resolution (status + physical page candidates)
    to each source_ref, read-only, for PDF-link generation and the
    'unverified page' warning badge."""
    index = _census_index(queue_id)
    out = []
    for sr in source_refs:
        resolved = resolve_reference(index, sr)
        out.append(dict(sr, locator_status=resolved['status'],
                         physical_pages=resolved.get('proposed_pdf_pages', [])))
    return out


def _owner_rows(doc, kind):
    group = 'facts' if kind == 'FACT' else 'attributes'
    return doc.get(group, [])


def _gemini_claude_attribute_rows(doc, queue_id):
    """doc: native review.json shape (facts+attributes). Returns code -> row."""
    rows = {}
    for a in doc.get('attributes', []):
        rows[a['code']] = dict(
            role=a['role'], result=a['review_result'], rationale=a.get('rationale', ''),
            source_refs=_annotate_source_refs(queue_id, a.get('source_refs', [])),
        )
    return rows


def _chatgpt_attribute_rows(doc, queue_id):
    rows = {}
    for e in doc['entries']:
        letter, individually_reviewed, basis = translate_chatgpt_role(e['role'])
        source_refs = (e.get('evidence') or {}).get('source_refs', [])
        rows[e['code']] = dict(
            raw_role=e['role'], standardized_letter=letter, individually_reviewed=individually_reviewed,
            basis=basis, result=ROLE[letter] if letter else None,
            rationale=(e.get('evidence') or {}).get('rationale', ''),
            source_refs=_annotate_source_refs(queue_id, source_refs),
        )
    return rows


def attribute_comparison(queue_id):
    """All 40 standard attributes for one event, each with ChatGPT/Gemini/
    Claude judgments and an agreement classification. Read-only."""
    by_key = _source_rows_by_model_queue()
    chatgpt_doc = read_pinned(REPO_ROOT, by_key[('CHATGPT', queue_id)]['source'])
    gemini_doc = read_pinned(REPO_ROOT, by_key[('GEMINI', queue_id)]['source'])
    claude_doc = read_pinned(REPO_ROOT, by_key[('CLAUDE', queue_id)]['source'])

    chatgpt_rows = _chatgpt_attribute_rows(chatgpt_doc, queue_id)
    gemini_rows = _gemini_claude_attribute_rows(gemini_doc, queue_id)
    claude_rows = _gemini_claude_attribute_rows(claude_doc, queue_id)
    std = standard_attributes()

    out = []
    for code in sorted(std):
        c, g, cl = chatgpt_rows[code], gemini_rows[code], claude_rows[code]
        results = [r['result'] for r in (c, g, cl) if r['result'] is not None]
        if c['standardized_letter'] is None:
            agreement = 'INPUT_INCOMPLETE'
        elif len(set(results)) == 1:
            agreement = 'AGREEMENT'
        else:
            agreement = 'DISAGREEMENT'
        out.append(dict(
            code=code, name=std[code]['name'], definition=std[code]['definition'],
            principle_code=std[code]['principle_code'],
            chatgpt=c, gemini=g, claude=cl, agreement=agreement,
        ))
    return out


def event_meta(queue_id):
    for e in event_list():
        if e['queue_id'] == queue_id:
            return e
    raise ValueError('unknown queue_id: ' + queue_id)
