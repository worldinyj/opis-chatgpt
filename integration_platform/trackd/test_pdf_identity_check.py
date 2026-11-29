import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter

from pdf_identity_check import check


def make_pdf(path, n_pages):
    w = PdfWriter()
    for _ in range(n_pages):
        w.add_blank_page(width=200, height=200)
    with open(path, 'wb') as f:
        w.write(f)


class PdfIdentityCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_mismatched_fixture_reports_both_mismatches(self):
        path = Path(self.tmp.name) / 'fixture.pdf'
        make_pdf(path, 5)
        result = check('ROOT-001', path)
        self.assertEqual(result['sha256_status'], 'MISMATCH')
        self.assertEqual(result['page_count_status'], 'MISMATCH')
        self.assertEqual(result['overall'], 'NOT_VERIFIED')
        self.assertEqual(result['actual_page_count'], 5)

    def test_page_count_matches_when_constructed_to_match(self):
        """ROOT-001's metadata.yaml records page_count=35; build a fixture
        with exactly that many pages to confirm the page-count match path
        (the SHA-256 will still mismatch since this isn't the real file)."""
        path = Path(self.tmp.name) / 'fixture35.pdf'
        make_pdf(path, 35)
        result = check('ROOT-001', path)
        self.assertEqual(result['registered_page_count'], 35)
        self.assertEqual(result['page_count_status'], 'MATCH')
        self.assertEqual(result['sha256_status'], 'MISMATCH')
        self.assertEqual(result['overall'], 'NOT_VERIFIED')


if __name__ == '__main__':
    unittest.main()
