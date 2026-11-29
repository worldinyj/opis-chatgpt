"""Actual Django HTTP/CSRF/session tests for the Track C-1..C-4 review UI.
Reads REAL data (the 38 real events via the R5 pinned manifest) but
never writes to the synthetic consensus DB; draft decisions go to a
disposable temp SQLite file, and PDF access is tested against a small
locally-generated fixture file, never a real report."""
import hashlib
import os
import tempfile
from pathlib import Path

os.environ.pop('OPIS_LOCAL_WORKSPACE', None)
os.environ['DJANGO_SETTINGS_MODULE'] = 'local_settings'
import django  # noqa: E402
django.setup()  # noqa: E402

from django.contrib.auth.models import Group, User  # noqa: E402
from django.test import Client, TestCase, override_settings  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402

EVENT_LIST_URL = '/review/events/'
DETAIL_URL = '/review/events/ROOT-001/'
PDF_URL = '/review/events/ROOT-001/pdf/'
CSV_URL = '/review/events/ROOT-001/export.csv'
UNKNOWN_DETAIL_URL = '/review/events/ROOT-999/'


class ReviewUiTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.draft_db = Path(self.tmp.name) / 'drafts.sqlite'
        self.pdf_dir = Path(self.tmp.name) / 'pdfs'
        self.pdf_dir.mkdir()
        self.pdf_bytes = b'%PDF-1.4\n% fixture only, not a real report\n%%EOF\n'
        (self.pdf_dir / '250112W2.pdf').write_bytes(self.pdf_bytes)  # ROOT-001's event_id
        self.real_sha = hashlib.sha256(self.pdf_bytes).hexdigest()

        cfg = override_settings(OPIS_REVIEW_DRAFT_DB_PATH=str(self.draft_db), OPIS_PDF_SOURCE_DIR=str(self.pdf_dir))
        cfg.enable()
        self.addCleanup(cfg.disable)

        for role in ('EXPERT', 'QA', 'READER'):
            group = Group.objects.create(name=role)
            user = User.objects.create_user(username='fixture:' + role.lower(), password='synthetic-test-password')
            user.groups.add(group)
        self.c = Client(enforce_csrf_checks=True)

    def login(self, role='expert'):
        self.assertTrue(self.c.login(username='fixture:' + role, password='synthetic-test-password'))

    # -- auth / permissions --------------------------------------------
    def test_event_list_requires_login(self):
        self.assertEqual(self.c.get(EVENT_LIST_URL).status_code, 302)

    def test_event_detail_requires_login(self):
        self.assertEqual(self.c.get(DETAIL_URL).status_code, 302)

    def test_pdf_requires_login(self):
        self.assertEqual(self.c.get(PDF_URL).status_code, 302)

    def test_unknown_queue_id_is_404_not_500(self):
        self.login()
        self.assertEqual(self.c.get(UNKNOWN_DETAIL_URL).status_code, 404)
        self.assertEqual(self.c.get('/review/events/ROOT-999/pdf/').status_code, 404)

    # -- event list (C-1) ------------------------------------------------
    def test_event_list_shows_real_events_and_summary(self):
        self.login()
        resp = self.c.get(EVENT_LIST_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'ROOT-001')
        self.assertContains(resp, '전체 현황 대시보드')

    def test_event_list_filter_by_plant(self):
        self.login()
        resp = self.c.get(EVENT_LIST_URL, {'plant': '월성'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'ROOT-001')

    def test_event_list_filter_excludes_nonmatching_year(self):
        self.login()
        resp = self.c.get(EVENT_LIST_URL, {'year': '1900'})
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, 'ROOT-001')

    # -- 40-attribute comparison (C-2) -----------------------------------
    def test_event_detail_shows_three_model_comparison_and_undetermined(self):
        self.login()
        resp = self.c.get(DETAIL_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'ChatGPT')
        self.assertContains(resp, 'Gemini')
        self.assertContains(resp, 'Claude')
        self.assertContains(resp, 'UNDETERMINED')  # at least one legacy-residual attribute exists

    def test_reader_cannot_see_edit_form(self):
        self.login('reader')
        resp = self.c.get(DETAIL_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, '이 속성 초안 저장')

    def test_expert_sees_edit_form(self):
        self.login('expert')
        self.assertContains(self.c.get(DETAIL_URL), '이 속성 초안 저장')

    # -- draft decisions (C-4) -------------------------------------------
    def test_reader_cannot_post_draft(self):
        self.login('reader')
        self.c.get(DETAIL_URL)
        self.c.get('/accounts/login/')  # reader's view has no form; borrow a csrftoken cookie from the login page
        resp = self.c.post(DETAIL_URL, dict(code='PA1', decision='SELECTED', reason='r'),
                            HTTP_X_CSRFTOKEN=self.c.cookies['csrftoken'].value)
        self.assertEqual(resp.status_code, 403)

    def test_expert_can_post_and_see_persisted_draft(self):
        self.login('expert')
        self.c.get(DETAIL_URL)
        resp = self.c.post(DETAIL_URL, dict(code='PA1', decision='NOT_SELECTED', reason='합성 시험 사유'),
                            HTTP_X_CSRFTOKEN=self.c.cookies['csrftoken'].value)
        self.assertEqual(resp.status_code, 302)
        followup = self.c.get(DETAIL_URL)
        self.assertContains(followup, 'NOT_SELECTED')
        self.assertContains(followup, '합성 시험 사유')

    def test_csrf_enforced_on_draft_post(self):
        self.login('expert')
        resp = self.c.post(DETAIL_URL, dict(code='PA1', decision='SELECTED', reason='r'))
        self.assertEqual(resp.status_code, 403)

    def test_draft_disabled_without_configured_db(self):
        self.login('expert')
        with override_settings(OPIS_REVIEW_DRAFT_DB_PATH=None):
            self.c.get(DETAIL_URL)
            self.c.get('/accounts/login/')  # form is hidden when draft saving is disabled; borrow a csrftoken cookie
            resp = self.c.post(DETAIL_URL, dict(code='PA1', decision='SELECTED', reason='r'),
                                HTTP_X_CSRFTOKEN=self.c.cookies['csrftoken'].value)
            self.assertEqual(resp.status_code, 503)

    # -- PDF viewer (C-3) --------------------------------------------------
    def test_pdf_not_configured(self):
        self.login()
        with override_settings(OPIS_PDF_SOURCE_DIR=None):
            self.assertEqual(self.c.get(PDF_URL).status_code, 404)

    def test_pdf_missing_file(self):
        self.login()
        self.assertEqual(self.c.get('/review/events/ROOT-002/pdf/').status_code, 404)

    def test_pdf_hash_mismatch_warns_instead_of_serving(self):
        self.login()
        resp = self.c.get(PDF_URL)
        self.assertEqual(resp.status_code, 409)
        self.assertContains(resp, '검증 경고', status_code=409)

    def test_pdf_served_after_explicit_ack(self):
        self.login()
        resp = self.c.get(PDF_URL, {'ack': '1'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')

    # -- export (C-4) -------------------------------------------------------
    def test_csv_export_contains_all_40_rows(self):
        self.login()
        resp = self.c.get(CSV_URL)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'text/csv; charset=utf-8')
        body = resp.content.decode('utf-8')
        self.assertEqual(len(body.strip().splitlines()), 41)  # header + 40 attributes


if __name__ == '__main__':
    raise SystemExit(bool(DiscoverRunner(verbosity=2).run_tests(['test_review_ui'])))
