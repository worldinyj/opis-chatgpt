"""Read-only real-event review screens (Track C-1/C-2/C-3/C-4), plus a
DRAFT-only decision note endpoint. Reuses the existing fixture auth
scheme (expert_review.django_views.fixture_role) rather than building a
new one. Nothing here writes to c02_sqlite.py's synthetic consensus DB;
draft notes go to the separate draft_store (see that module's docstring).
Every page is explicitly labeled 참고용/열람 전용 -- not an approval.
"""
import csv
import io
import os
from datetime import datetime, timezone

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect
from django.urls import path
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods

from review_ui import data_sources as ds
from review_ui import draft_store as store
from review_ui.pdf_security import resolve_pdf_path, verify_identity, PdfNotConfigured, PdfNotAvailable
from expert_review.django_views import fixture_role

VALID_QUEUE_IDS = None  # populated lazily from the manifest, never from request input


def _valid_queue_ids():
    global VALID_QUEUE_IDS
    if VALID_QUEUE_IDS is None:
        VALID_QUEUE_IDS = {e['queue_id'] for e in ds.event_list()}
    return VALID_QUEUE_IDS


def _draft_db():
    path = getattr(settings, 'OPIS_REVIEW_DRAFT_DB_PATH', None)
    if not path:
        return None
    return store.connect(path)


@login_required
@require_http_methods(['GET'])
def event_list(request):
    try:
        role = fixture_role(request.user)
    except PermissionError:
        return HttpResponseForbidden('Access denied')
    events = ds.event_list()

    q_plant = request.GET.get('plant', '').strip()
    q_year = request.GET.get('year', '').strip()
    q_status = request.GET.get('status', '').strip()  # '', 'complete', 'legacy_pending'

    def keep(e):
        if q_plant and q_plant != (e['plant_site'] or ''):
            return False
        if q_year and not (e['event_date'] or '').startswith(q_year):
            return False
        if q_status == 'complete' and e['chatgpt_legacy_pending'] > 0:
            return False
        if q_status == 'legacy_pending' and e['chatgpt_legacy_pending'] == 0:
            return False
        return True

    filtered = [e for e in events if keep(e)]
    db = _draft_db()
    if db is not None:
        for e in filtered:
            e['expert_review_progress'] = store.progress_for_event(db, e['queue_id'], 40)['reviewed']
        db.close()

    plants = sorted({e['plant_site'] for e in events if e['plant_site']})
    years = sorted({(e['event_date'] or '')[:4] for e in events if e['event_date']})
    summary = dict(
        events=len(events),
        pdf_available=sum(1 for e in events if e['pdf_available']),
        chatgpt_reviewed_total=sum(e['chatgpt_reviewed'] for e in events),
        chatgpt_legacy_pending_total=sum(e['chatgpt_legacy_pending'] for e in events),
        chatgpt_slots_total=sum(e['chatgpt_total'] for e in events),
        expert_review_progress_total=sum(e['expert_review_progress'] for e in events),
    )
    return render(request, 'review_ui/event_list.html', dict(
        events=filtered, total=len(events), shown=len(filtered), role=role, summary=summary,
        plants=plants, years=years, q_plant=q_plant, q_year=q_year, q_status=q_status,
    ))


@login_required
@require_http_methods(['GET', 'POST'])
def event_detail(request, queue_id):
    try:
        role = fixture_role(request.user)
    except PermissionError:
        return HttpResponseForbidden('Access denied')
    if queue_id not in _valid_queue_ids():
        raise Http404('unknown event')

    db = _draft_db()
    if request.method == 'POST':
        if role != 'EXPERT':
            if db is not None:
                db.close()
            return HttpResponseForbidden('READER/QA cannot submit draft decisions')
        code = request.POST.get('code', '')
        decision = request.POST.get('decision', '')
        reason = request.POST.get('reason', '')
        if db is None:
            return HttpResponse('OPIS_REVIEW_DRAFT_DB_PATH not configured; draft saving disabled', status=503)
        try:
            store.add(db, queue_id, code, decision, reason, request.user.get_username(),
                      datetime.now(timezone.utc).isoformat())
        except ValueError as exc:
            db.close()
            return HttpResponse(str(exc), status=400)
        db.close()
        return redirect('review_ui_event_detail', queue_id=queue_id)

    rows = ds.attribute_comparison(queue_id)
    if db is not None:
        for r in rows:
            r['draft'] = store.latest(db, queue_id, r['code'])
        db.close()
    else:
        for r in rows:
            r['draft'] = None
    meta = ds.event_meta(queue_id)
    return render(request, 'review_ui/event_detail.html', dict(
        meta=meta, rows=rows, role=role, can_edit=(role == 'EXPERT'),
        draft_disabled=(db is None and _draft_db() is None),
    ))


@login_required
@require_http_methods(['GET'])
def pdf_view(request, queue_id):
    try:
        fixture_role(request.user)
    except PermissionError:
        return HttpResponseForbidden('Access denied')
    if queue_id not in _valid_queue_ids():
        raise Http404('unknown event')
    meta = ds.event_meta(queue_id)
    base_dir = getattr(settings, 'OPIS_PDF_SOURCE_DIR', None)
    try:
        path = resolve_pdf_path(base_dir, meta['event_id'])
    except PdfNotConfigured:
        return render(request, 'review_ui/pdf_unavailable.html',
                      dict(meta=meta, reason='PDF_SOURCE_NOT_CONFIGURED'), status=404)
    except PdfNotAvailable:
        return render(request, 'review_ui/pdf_unavailable.html',
                      dict(meta=meta, reason='PDF_NOT_ON_FILE'), status=404)
    verified, actual_sha = verify_identity(path, meta['pdf_sha256'])
    if not verified and request.GET.get('ack') != '1':
        return render(request, 'review_ui/pdf_unavailable.html', dict(
            meta=meta, reason='HASH_MISMATCH', actual_sha=actual_sha, confirm_url=request.path + '?ack=1',
        ), status=409)
    return FileResponse(open(path, 'rb'), content_type='application/pdf')


@login_required
@require_http_methods(['GET'])
def export_csv(request, queue_id):
    try:
        fixture_role(request.user)
    except PermissionError:
        return HttpResponseForbidden('Access denied')
    if queue_id not in _valid_queue_ids():
        raise Http404('unknown event')
    rows = ds.attribute_comparison(queue_id)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['code', 'name', 'principle', 'chatgpt_raw_role', 'chatgpt_standardized_letter',
                'chatgpt_individually_reviewed', 'gemini_role', 'gemini_result', 'claude_role',
                'claude_result', 'agreement'])
    for r in rows:
        w.writerow([r['code'], r['name'], r['principle_code'], r['chatgpt']['raw_role'],
                    r['chatgpt']['standardized_letter'] or 'UNDETERMINED', r['chatgpt']['individually_reviewed'],
                    r['gemini']['role'], r['gemini']['result'], r['claude']['role'], r['claude']['result'],
                    r['agreement']])
    resp = HttpResponse(buf.getvalue(), content_type='text/csv; charset=utf-8')
    resp['Content-Disposition'] = f'attachment; filename="{queue_id}_attribute_comparison.csv"'
    return resp


urlpatterns = [
    path('review/events/', event_list, name='review_ui_event_list'),
    path('review/events/<str:queue_id>/', event_detail, name='review_ui_event_detail'),
    path('review/events/<str:queue_id>/pdf/', pdf_view, name='review_ui_pdf'),
    path('review/events/<str:queue_id>/export.csv', export_csv, name='review_ui_export_csv'),
]
