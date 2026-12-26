"""경기장 설정 넣기: python apply_arena.py <서버 저장소 폴더>. 필요한 줄만 끼워 넣고 나머지 글자와 줄바꿈은 그대로 둬요. 두 번 돌려도 바뀌지 않아요."""
import sys, os, json, re
D = os.path.join(sys.argv[1], 'config', 'cbvcore')
W = {"dim": "cbv:arena", "profile": "region", "build_permission": "cbv.build.arena"}

def put(name, pat, item, get, has):
    f = os.path.join(D, name); o = open(f, 'rb').read().decode('utf-8'); a = json.loads(o.lstrip('\ufeff'))
    if has(get(a)): print(name, '이미 들어 있음'); return
    m = list(re.finditer(pat, o)); assert len(m) == 1, (name, len(m))
    n = o[:m[0].end()] + item + o[m[0].end():]
    want = json.loads(item.rstrip().rstrip(',')); get(a).insert(0, want)
    assert json.loads(n.lstrip('\ufeff')) == a, name + ': 뜻이 다르게 바뀜'
    open(f, 'wb').write(n.encode('utf-8')); print(name, '바꿈')

put('protect.json', r'"worlds"\s*:\s*\[', json.dumps(W) + ', ', lambda a: a['worlds'], lambda l: any(x.get('dim') == 'cbv:arena' for x in l))
def nd(a):
    if isinstance(a, dict):
        if 'no_depart_dims' in a: return a['no_depart_dims']
        for v in a.values():
            r = nd(v)
            if r is not None: return r
put('dlc.json', r'"no_depart_dims"\s*:\s*\[', '"cbv:arena", ', nd, lambda l: 'cbv:arena' in l)
