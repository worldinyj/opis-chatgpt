#!/usr/bin/env python3
"""OPIS 원본 PDF SHA-256 일괄 검증.
사용: python3 verify_source_hashes.py <queue.json> <PDF가 있는 폴더> [--csv out.csv]
index/independent_source_queue_v1.json 의 expected_sha256/size/pages 와 폴더 내 모든 PDF(재귀)를 대조한다.
읽기 전용. PDF는 크기로 후보를 좁힌 뒤 해시를 계산한다.
"""
import sys, os, json, hashlib, csv, re

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def pages(p):
    try:
        import subprocess
        r = subprocess.run(['pdfinfo', p], capture_output=True, text=True, timeout=30)
        m = re.search(r'Pages:\s+(\d+)', r.stdout)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    try:
        d = open(p, 'rb').read()
        n = re.search(rb'/Type\s*/Pages\b[^>]*?/Count\s+(\d+)', d)
        return int(n.group(1)) if n else None
    except Exception:
        return None

def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    q = json.load(open(sys.argv[1], encoding='utf-8'))['cases']
    root = sys.argv[2]
    out = sys.argv[sys.argv.index('--csv') + 1] if '--csv' in sys.argv else None
    by_size = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith('.pdf'):
                p = os.path.join(dp, f)
                by_size.setdefault(os.path.getsize(p), []).append(p)
    rows = []
    for c in q:
        cands = by_size.get(c['expected_size_bytes'], [])
        status, found, got = 'NOT_FOUND', '', ''
        for p in cands:
            g = sha256(p)
            if g == c['expected_sha256']:
                status, found, got = 'MATCH', p, g; break
            status, found, got = 'HASH_MISMATCH', p, g
        if status == 'NOT_FOUND' and not cands:
            status = 'NO_FILE_WITH_EXPECTED_SIZE'
        pc = pages(found) if found else None
        if status == 'MATCH' and pc and c.get('expected_pdf_pages') and pc != c['expected_pdf_pages']:
            status = 'MATCH_PAGECOUNT_DIFF'
        rows.append([c['queue_id'], c['event_id'], status, c['expected_sha256'][:12], got[:12], pc, c.get('expected_pdf_pages'), found])
        print(f"{c['queue_id']} {c['event_id']:<11} {status:<28} pages={pc}/{c.get('expected_pdf_pages')}")
    ok = sum(r[2].startswith('MATCH') for r in rows)
    print(f"\n{ok}/{len(rows)} 일치")
    if out:
        with open(out, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['queue_id','event_id','status','expected12','actual12','pages','expected_pages','path']); w.writerows(rows)

if __name__ == '__main__':
    main()
