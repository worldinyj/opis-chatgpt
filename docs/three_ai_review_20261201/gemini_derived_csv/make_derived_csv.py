import json,csv,glob,re,sys,os,hashlib
BASE='/home/claude/worldinyj/opis-chatgpt/gemini/cases'
OUT='/home/claude/work/out/derived'
IDS=['ROOT-014','ROOT-015','ROOT-016','ROOT-017','ROOT-018','ROOT-019','ROOT-020','ROOT-021']
def fmt_pages(ps): return ','.join(str(p) for p in sorted(set(ps)))
report=[]
for d in sorted(glob.glob(BASE+'/*/*/v1')):
    st=json.load(open(d+'/INTAKE_STATUS.json'))
    if st['queue_id'] not in IDS: continue
    rv=json.load(open(d+'/review.json'))
    rpt=rv['source']['report_number']
    raw=open(d+'/excel_import.csv',encoding='utf-8-sig',newline='').read()
    rows=list(csv.DictReader(raw.splitlines(True) and open(d+'/excel_import.csv',encoding='utf-8-sig',newline='')))
    hdr=list(rows[0].keys()); attrs={a['code']:a for a in rv['attributes']}
    chk=dict(rows=len(rows),prefix_removed=0,source_filled=0,source_kept=0,other_cols_changed=0,
             rationale_exact=0,page_oob=0,no_refs=0)
    out=[]
    for r in rows:
        a=attrs[r['attribute_code']]; n=dict(r)
        m=re.match(r'^\[(\w+)\] ',r['rationale'])
        if m:
            n['rationale']=r['rationale'][m.end():]; chk['prefix_removed']+=1
        if n['rationale']==a['rationale']: chk['rationale_exact']+=1
        refs=a.get('source_refs') or []
        if not refs: chk['no_refs']+=1; chk['source_kept']+=1
        elif '인쇄쪽' in r['source']: chk['source_kept']+=1
        else:
            secs=[]; pgs=[]
            for s in refs:
                if s['section'] not in secs: secs.append(s['section'])
                pgs+=s.get('printed_pages',[])
                for p in s.get('pdf_pages',[]):
                    if p<1 or p>rv['source']['pdf_page_count']: chk['page_oob']+=1
            ids=','.join(a['fact_ids'])
            n['source']=f"KINS {rpt}; {', '.join(secs)}(인쇄쪽 p.{fmt_pages(pgs)}) [{ids}]"
            chk['source_filled']+=1
        for k in hdr:
            if k not in('rationale','source') and n[k]!=r[k]: chk['other_cols_changed']+=1
        out.append(n)
    fn=f"{OUT}/{st['queue_id']}_{st['event_id']}_excel_import.derived_v1.csv"
    with open(fn,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=hdr,quoting=csv.QUOTE_ALL); w.writeheader(); w.writerows(out)
    # re-read verify
    back=list(csv.DictReader(open(fn,encoding='utf-8-sig',newline='')))
    chk['reread_rationale_40of40']=sum(b['rationale']==attrs[b['attribute_code']]['rationale'] for b in back)
    chk['decision_role_match']=sum(b['review_result']==attrs[b['attribute_code']]['review_result'] for b in back)
    chk['orig_csv_sha256']=hashlib.sha256(open(d+'/excel_import.csv','rb').read()).hexdigest()
    chk['derived_sha256']=hashlib.sha256(open(fn,'rb').read()).hexdigest()
    chk['id']=st['queue_id']; report.append(chk)
json.dump(report,open(OUT+'/derived_verification.json','w'),ensure_ascii=False,indent=1)
for c in report: print({k:v for k,v in c.items() if 'sha' not in k})
