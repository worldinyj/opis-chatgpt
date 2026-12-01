import json,re,subprocess,sys,glob,os,collections
REPO=glob.glob(os.path.expanduser('~/mnt/opis-chatgpt'))[0]
PDFD=glob.glob(os.path.expanduser('~/mnt/*/'))
PDFD=[d for d in PDFD if 'opis-chatgpt' not in d][0]
def sh(*a,**k): return subprocess.run(a,capture_output=True,text=True,**k).stdout
q={c['queue_id']:c for c in json.loads(sh('git','-C',REPO,'show','origin/main:index/independent_source_queue_v1.json'))['cases']}
files=sh('git','-C',REPO,'ls-tree','-r','--name-only','origin/main').splitlines()
def review(m,ev):
    p=[f for f in files if f.startswith(m+'/cases/') and f'/{ev}/v1/review.json' in f][0]
    return json.loads(sh('git','-C',REPO,'show','origin/main:'+p))
def pdf_for(size):
    for f in glob.glob(PDFD+'*.pdf'):
        if os.path.getsize(f)==size: return f
def pages_text(pdf):
    n=int(re.search(r'Pages:\s+(\d+)',sh('pdfinfo',pdf)).group(1))
    out=sh('pdftotext','-layout',pdf,'-')
    pg=out.split('\f')[:n]
    return pg
def norm(s): return re.sub(r'\s+','',s)
def toks(s):
    t=set(re.findall(r'\d+(?:[.:,]\d+)*',s)); t={x for x in t if len(x)>=2}
    w={x for x in re.findall(r'[가-힣]{3,}',s)}
    return t,w
def cov(text,page_txt):
    n=norm(page_txt); t,w=toks(text); tot=len(t)+len(w)
    if tot==0: return None
    hit=sum(1 for x in t if x in n)+sum(1 for x in w if x[:max(2,len(x)-1)] in n)
    return hit/tot
res={}
for qid in sys.argv[1:]:
    c=q[qid]; ev=c['event_id']; pdf=pdf_for(c['expected_size_bytes']); pg=pages_text(pdf)
    foot={}
    for i,t in enumerate(pg,1):
        m=re.findall(r'-\s*(\d+)\s*-',t)
        if m: foot[i]=int(m[-1])
    from collections import Counter
    avg=sum(len(re.sub(r'\s','',t)) for t in pg)/max(1,len(pg))
    _all=''.join(pg); _ratio=len(re.findall(r'[가-힣]',_all))/max(1,len(re.sub(r'\s','',_all)))
    if avg<50 or _ratio<0.2:
        res[qid]={'pdf_pages':len(pg),'skipped':'NO_TEXT_LAYER (스캔본 또는 글꼴 깨짐, OCR 필요)'}; continue
    osrc='footer'
    if len(foot)>=5: OFF=Counter(i-v for i,v in foot.items()).most_common(1)[0][0]
    else:
        osrc='inferred_by_coverage'; best=(-1,4)
        facts_all=[f for m_ in ('gemini','claude') for f in review(m_,ev)['facts']]
        for cand in range(0,8):
            sc=[];
            for f in facts_all:
                pp=sorted({p for s in f.get('source_refs',[]) for p in s.get('printed_pages',[])})
                tx=''.join(pg[p+cand-1] for p in pp if 0<=p+cand-1<len(pg))
                v=cov(f['summary'],tx) if tx else None
                if v is not None: sc.append(v)
            m_=sum(sc)/len(sc) if sc else 0
            if m_>best[0]: best=(m_,cand)
        OFF=best[1]
    r={'pdf_pages':len(pg),'offset':OFF,'offset_source':osrc}
    for m in('gemini','claude'):
        d=review(m,ev); facts={f['id']:f for f in d['facts']}
        fr=[];badpage=0;tot=0;ok=0;unnum=0
        for fid,f in facts.items():
            pp=sorted({p for s in f.get('source_refs',[]) for p in s.get('printed_pages',[])})
            if not pp: fr.append((fid,None,'NO_PAGE')); continue
            txt=''
            for p in pp:
                tot+=1
                idx=p+OFF-1
                if idx<0 or idx>=len(pg): badpage+=1; continue
                if foot.get(p+OFF)==p: ok+=1; txt+=pg[idx]
                elif p+OFF not in foot: unnum+=1; txt+=pg[idx]
                else: badpage+=1; txt+=pg[idx]
            cv=cov(f['summary'],txt) if txt else None
            fr.append((fid,cv,pp))
        low=[(a,round(b,2),c_) for a,b,c_ in fr if b is not None and b<0.5]
        nocov=[a for a,b,c_ in fr if b is None]
        vals=[b for a,b,c_ in fr if b is not None]
        # attribute-level for selected rows
        ar=[]
        for a in d['attributes']:
            if a['role'] in('D','I'):
                pp=sorted({p for s in a.get('source_refs',[]) for p in s.get('printed_pages',[])})
                txt=''.join(pg[p+OFF-1] for p in pp if 0<=p+OFF-1<len(pg))
                ar.append((a['code'],cov(a['rationale'],txt) if txt else None,len(pp)))
        arlow=[(a,round(b,2) if b is not None else None,n) for a,b,n in ar if b is None or b<0.4]
        r[m]={'facts':len(facts),'cited_page_refs':tot,'footer_ok':ok,'footer_bad':badpage,'unnumbered':unnum,
              'fact_cov_mean':round(sum(vals)/len(vals),2) if vals else None,'facts_low(<0.5)':low,'facts_no_page_or_cov':nocov,
              'selected_rows':len(ar),'selected_low_or_nopage(<0.4)':arlow}
    res[qid]=r

for qid,r in res.items():
    if 'skipped' in r: print(qid,r['skipped']); continue
    print(qid,'pdf',r['pdf_pages'],'offset',r['offset'],r['offset_source'])
    for m in('gemini','claude'):
        x=r[m]; print(' ',m,'facts',x['facts'],'pageref ok/unnum/bad',x['footer_ok'],x['unnumbered'],x['footer_bad'],'cov',x['fact_cov_mean'],'lowfacts',len(x['facts_low(<0.5)']),'nocov',len(x['facts_no_page_or_cov']),'sel',x['selected_rows'],'sel_low',len(x['selected_low_or_nopage(<0.4)']))
        if x['facts_low(<0.5)']: print('    low:',x['facts_low(<0.5)'][:6])
        if x['selected_low_or_nopage(<0.4)']: print('    sel_low:',[(a,b) for a,b,n in x['selected_low_or_nopage(<0.4)']][:10])
json.dump(res,open('gc_result.json','w'),ensure_ascii=False)

