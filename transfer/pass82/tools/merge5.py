"""배틀패스 그림(out/, prov.json)을 지금 서버 팩 위에 얹어요: merge5.py <지금 팩.zip> <결과.zip>. 예전 파일은 하나도 빠지거나 바뀌면 안 돼요(글꼴과 paper 는 더하기만)."""
import sys,os,json,zipfile
base,dst=sys.argv[1:3];H=os.path.dirname(os.path.abspath(__file__));OUT=H+'/out'
z=zipfile.ZipFile(base);old={n:z.read(n) for n in z.namelist() if not n.endswith('/')};f=dict(old);chg=[]
for d,_,l in os.walk(OUT):
    for n in l:
        p=os.path.join(d,n);k=os.path.relpath(p,OUT).replace(os.sep,'/');b=open(p,'rb').read()
        if k in f and k.startswith('assets/minecraft/models/item/'):
            o=json.loads(f[k]);w=json.loads(b);have={json.dumps(x['predicate'],sort_keys=True) for x in o.get('overrides',[])}
            assert not have&{json.dumps(x['predicate'],sort_keys=True) for x in w['overrides']},('번호가 겹침',k)
            o['overrides']=sorted(o.get('overrides',[])+w['overrides'],key=lambda x:x['predicate'].get('custom_model_data',0));b=json.dumps(o,ensure_ascii=False).encode();chg.append(k)
        else: assert k not in f,('겹치는 파일',k)
        f[k]=b
k='assets/cbv/font/gui.json';g=json.loads(f[k]);have={c for p in g['providers'] for r in p.get('chars',[]) for c in r};new=json.load(open(H+'/prov.json'))
assert not have&{c for p in new for r in p['chars'] for c in r},'글자가 겹침'
g['providers']+=new;f[k]=json.dumps(g,ensure_ascii=False).encode();chg.append(k)
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as o:
    for n in sorted(f): o.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),f[n],zipfile.ZIP_DEFLATED)
q=zipfile.ZipFile(dst);names=set(q.namelist());assert not set(old)-names
diff=[n for n in old if q.read(n)!=old[n]];assert sorted(diff)==sorted(chg),diff
bad=[]
for n in names:
    if n.startswith('assets/cbv/models/') and n.endswith('.json'):
        for t in json.loads(q.read(n)).get('textures',{}).values():
            if t.startswith('cbv:') and f'assets/cbv/textures/{t[4:]}.png' not in names: bad.append((n,t))
    if n.startswith('assets/minecraft/models/item/') and n.endswith('.json'):
        for v in json.loads(q.read(n)).get('overrides',[]):
            if v['model'].startswith('cbv:') and f"assets/cbv/models/{v['model'][4:]}.json" not in names: bad.append((n,v))
for p in new:
    if f"assets/cbv/textures/{p['file'][4:]}" not in names: bad.append(p)
print('예전',len(old),'→',len(names),'바뀐 예전 파일',diff,'끊긴 것',bad)
