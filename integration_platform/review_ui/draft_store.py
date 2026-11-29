"""Append-only DRAFT decision notes for the real-event review UI (Track
C-4). Deliberately a separate, much simpler SQLite file from
c02_sqlite.py's synthetic consensus schema -- this store never claims
eligibility or approval, has no 'sealed snapshot' concept, and every row
it will ever hold has approved=0 by a hard CHECK constraint (not just a
default), so a future code change cannot silently start treating a draft
as approved.

The database file itself must live outside the repository (the caller
supplies its path, normally from an env var pointing at a workspace
directory analogous to local_web.py's OPIS_LOCAL_WORKSPACE) and must
never be committed.
"""
import sqlite3

DDL = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS draft_decision(
    id INTEGER PRIMARY KEY,
    queue_id TEXT NOT NULL,
    code TEXT NOT NULL,
    revision INTEGER NOT NULL CHECK(revision>0),
    decision TEXT NOT NULL CHECK(decision IN ('SELECTED','NOT_SELECTED','DEFERRED')),
    reason TEXT NOT NULL CHECK(length(reason)>0),
    actor TEXT NOT NULL,
    at TEXT NOT NULL,
    approved INTEGER NOT NULL DEFAULT 0 CHECK(approved=0),
    UNIQUE(queue_id,code,revision)
);
CREATE TRIGGER IF NOT EXISTS draft_decision_append_only_update
    BEFORE UPDATE ON draft_decision BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER IF NOT EXISTS draft_decision_append_only_delete
    BEFORE DELETE ON draft_decision BEGIN SELECT RAISE(ABORT,'append-only'); END;
"""


def connect(path):
    """path: a concrete file path outside the repository. ':memory:' is
    accepted for tests only."""
    db = sqlite3.connect(path)
    db.executescript(DDL)
    return db


def latest(db, queue_id, code):
    row = db.execute(
        'SELECT revision,decision,reason,actor,at FROM draft_decision '
        'WHERE queue_id=? AND code=? ORDER BY revision DESC LIMIT 1',
        (queue_id, code)).fetchone()
    if row is None:
        return None
    return dict(revision=row[0], decision=row[1], reason=row[2], actor=row[3], at=row[4])


def add(db, queue_id, code, decision, reason, actor, at):
    if decision not in ('SELECTED', 'NOT_SELECTED', 'DEFERRED'):
        raise ValueError('unknown decision: ' + repr(decision))
    if not reason or not reason.strip():
        raise ValueError('reason is required')
    prior = latest(db, queue_id, code)
    next_revision = (prior['revision'] + 1) if prior else 1
    with db:
        db.execute(
            'INSERT INTO draft_decision(queue_id,code,revision,decision,reason,actor,at) '
            'VALUES (?,?,?,?,?,?,?)',
            (queue_id, code, next_revision, decision, reason.strip(), actor, at))
    return next_revision


def progress_for_event(db, queue_id, total_attributes):
    n = db.execute(
        'SELECT count(DISTINCT code) FROM draft_decision WHERE queue_id=?', (queue_id,)
    ).fetchone()[0]
    return dict(reviewed=n, total=total_attributes)
