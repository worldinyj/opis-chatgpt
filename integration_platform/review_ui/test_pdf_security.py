import hashlib
import os
import tempfile
import unittest
from pathlib import Path

from pdf_security import resolve_pdf_path, verify_identity, PdfNotConfigured, PdfNotAvailable


class ResolvePdfPathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name) / 'pdfs'
        self.base.mkdir()
        (self.base / '250112W2.pdf').write_bytes(b'%PDF-1.4 fixture only, not a real report\n')

    def test_not_configured_when_base_dir_none(self):
        with self.assertRaises(PdfNotConfigured):
            resolve_pdf_path(None, '250112W2')

    def test_not_configured_when_base_dir_missing(self):
        with self.assertRaises(PdfNotConfigured):
            resolve_pdf_path(str(self.base / 'does-not-exist'), '250112W2')

    def test_resolves_existing_file(self):
        p = resolve_pdf_path(str(self.base), '250112W2')
        self.assertTrue(p.is_file())

    def test_missing_pdf_for_known_event_raises_not_available(self):
        with self.assertRaises(PdfNotAvailable):
            resolve_pdf_path(str(self.base), '999999NOPE')

    def test_path_traversal_in_event_id_is_blocked(self):
        """Even if a caller forgot to whitelist event_id first, a
        traversal-shaped value must never escape the base directory."""
        outside = Path(self.tmp.name) / 'secret.pdf'
        outside.write_bytes(b'should never be served')
        with self.assertRaises((PdfNotAvailable, PdfNotConfigured)):
            resolve_pdf_path(str(self.base), '../secret')

    def test_symlink_escape_is_blocked(self):
        outside = Path(self.tmp.name) / 'outside.pdf'
        outside.write_bytes(b'should never be served')
        link = self.base / 'LINKED.pdf'
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('symlinks not supported on this filesystem')
        with self.assertRaises(PdfNotAvailable):
            resolve_pdf_path(str(self.base), 'LINKED')


class VerifyIdentityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'f.pdf'
        self.path.write_bytes(b'content for hashing')
        self.real_sha = hashlib.sha256(b'content for hashing').hexdigest()

    def test_matching_hash_verified_true(self):
        ok, actual = verify_identity(self.path, self.real_sha)
        self.assertTrue(ok)
        self.assertEqual(actual, self.real_sha)

    def test_mismatched_hash_returns_false_not_raise(self):
        ok, actual = verify_identity(self.path, '0' * 64)
        self.assertFalse(ok)
        self.assertEqual(actual, self.real_sha)

    def test_none_expected_is_unverified(self):
        ok, _ = verify_identity(self.path, None)
        self.assertFalse(ok)


if __name__ == '__main__':
    unittest.main()
