import unittest

from event_registry import events, by_queue_id
from pdf_inventory import inventory


class EventRegistryTests(unittest.TestCase):
    def test_all_38_events_present(self):
        self.assertEqual(len(events()), 38)

    def test_queue_ids_are_root_001_to_038(self):
        qids = {e['queue_id'] for e in events()}
        self.assertEqual(qids, {f'ROOT-{i:03}' for i in range(1, 39)})

    def test_lookup_known_event(self):
        e = by_queue_id('ROOT-001')
        self.assertEqual(e['event_id'], '250112W2')

    def test_lookup_unknown_raises(self):
        with self.assertRaises(ValueError):
            by_queue_id('ROOT-999')

    def test_metadata_parsed_for_every_event(self):
        for e in events():
            self.assertIsNotNone(e['metadata'], e['queue_id'])


class PdfInventoryTests(unittest.TestCase):
    def test_covers_all_events(self):
        rows = inventory()
        self.assertEqual(len(rows), 38)

    def test_every_row_has_a_status(self):
        for r in inventory():
            self.assertIn(r['status'], ('AVAILABLE', 'MISSING_IDENTITY'))

    def test_available_rows_have_both_identifiers(self):
        for r in inventory():
            if r['status'] == 'AVAILABLE':
                self.assertIsNotNone(r['sha256'])
                self.assertIsNotNone(r['page_count'])


if __name__ == '__main__':
    unittest.main()
