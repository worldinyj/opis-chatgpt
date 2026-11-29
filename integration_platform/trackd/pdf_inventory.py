"""Track D-1: inventory of original-PDF availability and identifiers for
all 38 real events. Read-only; reports what metadata.yaml already
records (sha256, page_count, portal_verification) -- does not open or
require any actual PDF file to exist on this machine."""
import argparse
import csv
import json
import sys

from event_registry import events


def inventory():
    rows = []
    for e in events():
        meta = e['metadata'] or {}
        source = meta.get('source', {})
        plant = meta.get('plant', {})
        sha256 = source.get('sha256')
        page_count = source.get('page_count')
        rows.append(dict(
            queue_id=e['queue_id'], event_id=e['event_id'],
            title=meta.get('title'), event_date=meta.get('event_date'),
            plant_site=plant.get('site'), plant_unit=plant.get('unit'),
            sha256=sha256, page_count=page_count,
            portal_verification=source.get('portal_verification'),
            source_size_bytes=source.get('source_size_bytes'),
            status='AVAILABLE' if (sha256 and page_count) else 'MISSING_IDENTITY',
        ))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--format', choices=['json', 'csv'], default='json')
    args = parser.parse_args()
    rows = inventory()
    if args.format == 'json':
        print(json.dumps(dict(total=len(rows), available=sum(1 for r in rows if r['status'] == 'AVAILABLE'),
                               rows=rows), ensure_ascii=False, indent=2))
    else:
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
