# -*- coding: utf-8 -*-
"""체육관 7 퍼즐: 별자리 순간이동판. 섬 3x3 (c,r), 섬마다 모서리 칸 4개(0 북서,1 북동,2 남서,3 남동).
짝 판끼리 이어져요(양방향). 수정 구슬(손잡이) i 는 짝 묶음 하나(판 4개 a,b,c,d)를 바꿔요: 0 이면 a-b, c-d / 1 이면 a-d, c-b.
입구 섬 (0,1), 출구 섬 (2,1). 상태 = (섬, 손잡이 비트)."""
import random, collections, itertools
ENT, EXIT = (0, 1), (2, 1)
ISL = [(c, r) for r in range(3) for c in range(3)]
def pairs(P, bits):
    out = list(P['fixed'])
    for i, (a, b, c, d) in enumerate(P['groups']):
        out += [(a, b), (c, d)] if not (bits >> i) & 1 else [(a, d), (c, b)]
    return out
def solve(P, use_levers=True):
    nl = len(P['groups']) if use_levers else 0
    start = (ENT, 0); prev = {start: None}; q = collections.deque([start])
    while q:
        s = q.popleft(); isl, bits = s
        if isl == EXIT:
            path = []
            while s: path.append(s); s = prev[s]
            return path[::-1]
        nxt = []
        for a, b in pairs(P, bits):
            if a[0] == isl: nxt.append((b[0], bits))
            if b[0] == isl: nxt.append((a[0], bits))
        for i in range(nl):
            if P['levers'][i] == isl: nxt.append((isl, bits ^ (1 << i)))
        for t in nxt:
            if t not in prev: prev[t] = s; q.append(t)
    return None
def gen(seed, npair, nlev):
    R = random.Random(seed)
    slots = [(i, k) for i in ISL for k in range(4)]
    R.shuffle(slots)
    use = slots[:2 * npair]
    groups = []; rest = use
    for _ in range(nlev):
        g, rest = rest[:4], rest[4:]; groups.append(tuple(g))
    fixed = [(rest[2 * i], rest[2 * i + 1]) for i in range(len(rest) // 2)]
    levers = [R.choice([i for i in ISL if i not in (ENT, EXIT)]) for _ in range(nlev)]
    P = dict(fixed=fixed, groups=groups, levers=levers)
    # 같은 섬끼리 짝 금지 (어떤 상태든)
    for bits in range(1 << nlev):
        if any(a[0] == b[0] for a, b in pairs(P, bits)): return None
    if len(set(levers)) < nlev: return None
    return P
def score(P):
    s = solve(P)
    if not s: return None
    nl = len(P['groups'])
    if nl and solve(P, False): return None
    # 손잡이 하나만으로 풀리면 안 됨 (3번 방)
    if nl == 2:
        for keep in (0, 1):
            Q = dict(P, groups=[P['groups'][keep]], levers=[P['levers'][keep]], fixed=P['fixed'] + ([(P['groups'][1-keep][0], P['groups'][1-keep][1]), (P['groups'][1-keep][2], P['groups'][1-keep][3])]))
            if solve(Q): return None
    # 모든 섬에 닿을 수 있어야 (손잡이 써서)
    reach = set()
    for bits in range(1 << nl):
        for a, b in pairs(P, bits): reach |= {a[0], b[0]}
    if len(reach) < 9: return None
    return len(s)
if __name__ == '__main__':
    import json, sys
    best = {}
    for room, (npair, nlev) in {1: (6, 0), 2: (8, 1), 3: (10, 2)}.items():
        cand = []
        for seed in range(40000):
            P = gen(seed, npair, nlev)
            if not P: continue
            sc = score(P)
            if sc: cand.append((sc, seed, P))
        cand.sort(key=lambda t: -t[0])
        print(room, len(cand), [c[:2] for c in cand[:5]])
        best[room] = cand[0]
    json.dump({k: dict(seed=v[1], steps=v[0], **v[2]) for k, v in best.items()}, open('/tmp/eg/g7/rooms.json', 'w'))
