"""Track D-2: verify a LOCAL original PDF file's SHA-256 and page count
against the value already registered in metadata.yaml for that event.
Never reads the PDF's content for anything beyond hashing and counting
pages -- does not extract, display, or store report text."""
import argparse
import hashlib
import json
from pathlib import Path

from pypdf import PdfReader

from event_registry import by_queue_id


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def page_count_of(path):
    return len(PdfReader(str(path)).pages)


def check(queue_id, pdf_path):
    e = by_queue_id(queue_id)
    meta = e['metadata'] or {}
    source = meta.get('source', {})
    registered_sha256 = source.get('sha256')
    registered_pages = source.get('page_count')

    actual_sha256 = sha256_of(pdf_path)
    actual_pages = page_count_of(pdf_path)

    sha_status = (
        'NOT_REGISTERED' if registered_sha256 is None
        else 'MATCH' if actual_sha256 == registered_sha256
        else 'MISMATCH')
    page_status = (
        'NOT_REGISTERED' if registered_pages is None
        else 'MATCH' if actual_pages == registered_pages
        else 'MISMATCH')

    return dict(
        queue_id=queue_id, event_id=e['event_id'], pdf_path=str(pdf_path),
        registered_sha256=registered_sha256, actual_sha256=actual_sha256, sha256_status=sha_status,
        registered_page_count=registered_pages, actual_page_count=actual_pages, page_count_status=page_status,
        overall='VERIFIED' if sha_status == 'MATCH' and page_status == 'MATCH' else 'NOT_VERIFIED',
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('queue_id')
    parser.add_argument('pdf_path', type=Path)
    args = parser.parse_args()
    if not args.pdf_path.is_file():
        raise SystemExit('no such file: ' + str(args.pdf_path))
    print(json.dumps(check(args.queue_id, args.pdf_path), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
