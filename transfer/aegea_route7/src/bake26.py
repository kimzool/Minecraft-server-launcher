"""P2 굽기: P1 지형+유적 위에 올리바·1번 도로 편집을 얹어 r.0.2 를 다시 굽기"""
import sys,pickle,os,numpy as np,math,zlib,collections
sys.path.insert(0,'/tmp/ae'); sys.path.insert(0,'/tmp/ae/p2')
import importlib.util
spec=importlib.util.spec_from_file_location('bk','/tmp/ae/bake.py'); bk=importlib.util.module_from_spec(spec); sys.argv=['bake.py']; spec.loader.exec_module(bk)
import os as _o
E,BE,TREES,BB=pickle.load(open(_o.environ['EDITS'],'rb'))
extra=np.array([(x,y,z,bk.sid(b if ':' in b else 'minecraft:'+b)) for (x,y,z),b in E.items()],np.int32)
bk.AR=np.concatenate([bk.AR,extra])          # 뒤에 오는 값이 이김
BEC=collections.defaultdict(list)
for (x,y,z),n in BE.items():
    dct=dict(n); dct.update({'x':('i',x),'y':('i',y),'z':('i',z),'keepPacked':('b',0)}); BEC[(x>>4,z>>4)].append(dct)
_chunk=bk.chunk_nbt
def chunk_nbt(gx_,gz_,col,bio):
    data=_chunk(gx_,gz_,col,bio)
    if (gx_,gz_) not in BEC: return data
    root=bk.nbtlib.loads(zlib.decompress(data))   # 다시 만들기 (block_entities 넣기)
    return None
# block_entities 를 넣기 위해 chunk_nbt 를 감싸는 대신 nbtlib.dumps 직전에 끼워 넣음
_dumps=bk.nbtlib.dumps
def dumps(root):
    k=(root['xPos'][1],root['zPos'][1])
    if k in BEC: root['block_entities']=('list',('c',BEC[k]))
    return _dumps(root)
bk.nbtlib.dumps=dumps
out=_o.environ['OUTR']
os.makedirs(out,exist_ok=True)
for rx,rz in ((0,0),(1,0),(0,1),(1,1)):
    print('chunks',bk.region(rx,rz,out))
print('states',len(bk.ST),'BE chunks',len(BEC))
