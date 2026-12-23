"""두 .mca 를 청크별로 비교: 압축 풀린 내용이 다른 청크 목록 (청크 좌표 cx,cz 월드 기준)"""
import sys, zlib, struct, json
def chunks(p):
    d = open(p, 'rb').read(); out = {}
    for i in range(1024):
        off = int.from_bytes(d[i*4:i*4+3], 'big'); n = d[i*4+3]
        if not off: continue
        o = off*4096; ln = struct.unpack('>I', d[o:o+4])[0]; comp = d[o+4]
        raw = d[o+5:o+4+ln]
        out[i] = zlib.decompress(raw) if comp == 2 else raw
    return out
a, b, rx, rz = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
A, Bc = chunks(a), chunks(b)
diff = sorted(i for i in set(A) | set(Bc) if A.get(i) != Bc.get(i))
lst = [[rx*32 + i % 32, rz*32 + i // 32] for i in diff]
print(len(diff), 'chunks differ')
if len(sys.argv) > 5: json.dump(lst, open(sys.argv[5], 'w'))
