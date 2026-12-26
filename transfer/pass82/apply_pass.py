"""배틀패스 설정 넣기: python apply_pass.py <서버 저장소 폴더>. 필요한 줄만 글자로 끼워 넣고 나머지 글자와 줄바꿈은 그대로 둬요. 두 번 돌려도 바뀌지 않아요."""
import sys, os, json, re
D = os.path.join(sys.argv[1], 'config', 'cbvcore')
C = os.path.dirname(os.path.abspath(__file__)); X = json.load(open(os.path.join(C, 'pass_values.json'), encoding='utf-8'))

def rd(n):
    return open(os.path.join(D, n), 'rb').read().decode('utf-8')

def wr(n, old, new, check):
    a, b = json.loads(old.lstrip('\ufeff')), json.loads(new.lstrip('\ufeff'))
    check(a); assert a == b, n + ': 뜻이 다르게 바뀜'
    if new != old:
        open(os.path.join(D, n), 'wb').write(new.encode('utf-8'))
    print(n, '바꿈' if new != old else '이미 들어 있음')

def nl(s): return '\r\n' if '\r\n' in s else '\n'

def after(s, pat, add):
    m = list(re.finditer(pat, s)); assert len(m) == 1, (pat, len(m))
    return s[:m[0].end()] + add + s[m[0].end():]

def dump(o): return json.dumps(o, ensure_ascii=False)

# pack.json
s = o = rd('pack.json'); p = json.loads(s)
assert p['sha1'] in (X['old_sha1'], X['sha1']), ('팩이 4판이 아님', p['sha1'])
s = s.replace(json.dumps(p['url']), json.dumps(X['url'])).replace(p['sha1'], X['sha1'])
if 'pass' not in p['themes']: s = after(s, r'"themes"\s*:\s*\{', nl(s) + '  "pass": ' + dump(X['theme']) + ',')
if 'BattlePass' not in p['screens']: s = after(s, r'"screens"\s*:\s*\{', nl(s) + '  "BattlePass": "pass",')
def ck(a): a['url'] = X['url']; a['sha1'] = X['sha1']; a['themes']['pass'] = X['theme']; a['screens']['BattlePass'] = 'pass'
wr('pack.json', o, s, ck)

# choices.json
s = o = rd('choices.json'); t = json.loads(s)['choices']['cat_today']
if not any(x['action'].get('type') == 'pass' for x in t['options']):
    assert all(x['slot'] != 4 for x in t['options']), '4번 칸이 차 있음'
    i = s.index('"cat_today"', s.index('"choices"')); m = re.compile(r'"options"\s*:\s*\[').search(s, i)
    s = s[:m.end()] + nl(s) + '     ' + dump(X['option']) + ',' + s[m.end():]
def ck(a):
    l = a['choices']['cat_today']['options']
    if not any(x['action'].get('type') == 'pass' for x in l): l.insert(0, X['option'])
wr('choices.json', o, s, ck)

# guide.json
K = '[[/시즌 주간 순위 상|/시즌]]'; A = '\n[[/배틀패스 배틀패스|/배틀패스]]'
s = o = rd('guide.json')
if '|/배틀패스]]' not in s:
    assert s.count(K) == 1, ('/시즌 줄', s.count(K)); s = s.replace(K, K + '\\n' + A[1:])
def walk(v):
    if isinstance(v, dict): return {k: walk(x) for k, x in v.items()}
    if isinstance(v, list): return [walk(x) for x in v]
    return v.replace(K, K + A) if isinstance(v, str) and K in v and A not in v else v
def ck(a):
    b = walk(a); a.clear(); a.update(b)
wr('guide.json', o, s, ck)
