import sqlite3
import unittest

import draft_store as store


class DraftStoreTests(unittest.TestCase):
    def setUp(self):
        self.db = store.connect(':memory:')

    def test_add_and_latest(self):
        store.add(self.db, 'ROOT-001', 'PA1', 'SELECTED', 'test reason', 'reviewer', '2026-11-30')
        row = store.latest(self.db, 'ROOT-001', 'PA1')
        self.assertEqual(row['decision'], 'SELECTED')
        self.assertEqual(row['revision'], 1)

    def test_revision_increments_append_only(self):
        store.add(self.db, 'ROOT-001', 'PA1', 'SELECTED', 'r1', 'a', 't1')
        store.add(self.db, 'ROOT-001', 'PA1', 'NOT_SELECTED', 'r2', 'a', 't2')
        row = store.latest(self.db, 'ROOT-001', 'PA1')
        self.assertEqual(row['revision'], 2)
        self.assertEqual(row['decision'], 'NOT_SELECTED')
        self.assertEqual(self.db.execute('SELECT count(*) FROM draft_decision').fetchone()[0], 2)

    def test_cannot_update_existing_row(self):
        store.add(self.db, 'ROOT-001', 'PA1', 'SELECTED', 'r1', 'a', 't1')
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE draft_decision SET decision='DEFERRED'")

    def test_cannot_delete_existing_row(self):
        store.add(self.db, 'ROOT-001', 'PA1', 'SELECTED', 'r1', 'a', 't1')
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('DELETE FROM draft_decision')

    def test_cannot_insert_approved_row(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO draft_decision(queue_id,code,revision,decision,reason,actor,at,approved) "
                "VALUES ('ROOT-001','PA1',1,'SELECTED','r','a','t',1)")

    def test_unknown_decision_rejected(self):
        with self.assertRaises(ValueError):
            store.add(self.db, 'ROOT-001', 'PA1', 'MAYBE', 'r', 'a', 't')

    def test_empty_reason_rejected(self):
        with self.assertRaises(ValueError):
            store.add(self.db, 'ROOT-001', 'PA1', 'SELECTED', '   ', 'a', 't')

    def test_progress_counts_distinct_attributes_not_revisions(self):
        store.add(self.db, 'ROOT-001', 'PA1', 'SELECTED', 'r1', 'a', 't1')
        store.add(self.db, 'ROOT-001', 'PA1', 'NOT_SELECTED', 'r2', 'a', 't2')
        store.add(self.db, 'ROOT-001', 'PA2', 'DEFERRED', 'r3', 'a', 't3')
        progress = store.progress_for_event(self.db, 'ROOT-001', 40)
        self.assertEqual(progress, dict(reviewed=2, total=40))

    def test_no_draft_returns_none(self):
        self.assertIsNone(store.latest(self.db, 'ROOT-999', 'PA1'))


if __name__ == '__main__':
    unittest.main()
