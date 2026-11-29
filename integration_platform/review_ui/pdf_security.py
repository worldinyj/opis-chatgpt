"""Path-safe access to locally-held original PDFs (never committed to
this repository -- .gitignore excludes *.pdf and sources_local/).

Security model: the view layer never accepts a filename or path
component from the request. It only accepts a queue_id, which must be
one of the 38 known ROOT-NNN values from the R5 manifest (a closed
whitelist resolved server-side); this module then maps that to a fixed
'<event_id>.pdf' filename under a single configured base directory and
refuses to serve anything whose resolved, realpath'd location is not
strictly inside that base directory (blocks symlink escapes and any
residual traversal). No case needs the caller to supply a filename at
all, so classic '../' traversal has no injection point to begin with.
"""
import hashlib
from pathlib import Path


class PdfNotConfigured(Exception):
    pass


class PdfNotAvailable(Exception):
    pass


class PdfIdentityMismatch(Exception):
    pass


def resolve_pdf_path(base_dir, event_id):
    """base_dir: configured local directory (string or None). event_id:
    already validated against the 38-event whitelist by the caller.
    Returns a Path, or raises PdfNotConfigured/PdfNotAvailable. Never
    accepts or constructs a path from unvalidated user input."""
    if not base_dir:
        raise PdfNotConfigured('OPIS_PDF_SOURCE_DIR is not set')
    base = Path(base_dir).resolve()
    if not base.is_dir():
        raise PdfNotConfigured('configured PDF source dir does not exist: ' + str(base))
    candidate = (base / f'{event_id}.pdf').resolve()
    try:
        candidate.relative_to(base)
    except ValueError:
        raise PdfNotAvailable('resolved path escapes the configured base directory')
    if candidate.is_symlink() or not candidate.is_file():
        raise PdfNotAvailable(f'no PDF on file for event {event_id}')
    return candidate


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def verify_identity(path, expected_sha256):
    """Returns (verified: bool, actual_sha256: str). Never raises on a
    mismatch -- callers must surface it as a visible warning (per the
    requirement that unverified pages show a warning, not a silent
    substitution), not an error page."""
    actual = sha256_of(path)
    return (expected_sha256 is not None and actual == expected_sha256), actual
