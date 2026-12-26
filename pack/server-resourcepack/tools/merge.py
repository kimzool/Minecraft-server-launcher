"""예전 서버 팩 위에 새 화면(out/)을 얹어요: python3 merge.py <지금 서버가 보내는 팩.zip> <결과.zip>
예전 팩에 있던 파일은 하나도 빠지면 안 되고, 겹치는 모델은 overrides 를 번호 순서로 합쳐요."""
import sys,os,json,zipfile
base,dst=sys.argv[1:3];OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')
MINE=set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mine.json'))))   # 지난 팩에서 우리가 그린 파일: 새로 그린 것으로 바꿔도 돼요
z=zipfile.ZipFile(base);f={n:z.read(n) for n in z.namelist() if not n.endswith('/')};old=dict(f)
for d,_,l in os.walk(OUT):
    for n in l:
        p=os.path.join(d,n);k=os.path.relpath(p,OUT).replace(os.sep,'/');b=open(p,'rb').read()
        if k in f and f[k]!=b:
            if k=='pack.mcmeta': pass
            elif k.startswith('assets/minecraft/models/item/'):
                o=json.loads(f[k]);w=json.loads(b);m={json.dumps(x['predicate'],sort_keys=True):x for x in o.get('overrides',[])+w.get('overrides',[])}
                assert all(m[json.dumps(x['predicate'],sort_keys=True)]==x for x in o.get('overrides',[])),('번호가 겹침',k)
                o['overrides']=sorted(m.values(),key=lambda x:x['predicate'].get('custom_model_data',0));b=json.dumps(o,ensure_ascii=False).encode()
            elif k in MINE: pass
            else: raise SystemExit('겹치는 파일: '+k)
        f[k]=b
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as o:
    for k in sorted(f): o.writestr(zipfile.ZipInfo(k,(2026,1,1,0,0,0)),f[k],zipfile.ZIP_DEFLATED)
n=zipfile.ZipFile(dst);names=set(n.namelist());assert not set(old)-names
print('예전',len(old),'합친 뒤',len(names),'내용이 바뀐 예전 파일',[k for k in old if n.read(k)!=old[k]])
# 모델이 가리키는 그림이 모두 있는지
bad=[]
for k in names:
    if k.startswith('assets/cbv/models/') and k.endswith('.json'):
        for t in json.loads(n.read(k)).get('textures',{}).values():
            if t.startswith('cbv:') and f'assets/cbv/textures/{t[4:]}.png' not in names: bad.append((k,t))
    if k.startswith('assets/minecraft/models/item/'):
        for v in json.loads(n.read(k)).get('overrides',[]):
            if v['model'].startswith('cbv:') and f"assets/cbv/models/{v['model'][4:]}.json" not in names: bad.append((k,v))
print('끊긴 것',bad)
