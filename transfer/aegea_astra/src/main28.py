import sys; sys.path.insert(0,'/tmp/ae/p2'); sys.path.insert(0,'/tmp/ae/p4'); sys.path.insert(0,'/tmp/ae/p5'); sys.path.insert(0,'/tmp/ae/p6'); sys.path.insert(0,'/tmp/ae/p8'); sys.path.insert(0,'/tmp/ae/p11'); sys.path.insert(0,'/tmp/ae/p12'); sys.path.insert(0,'/tmp/ae/p13'); sys.path.insert(0,'/tmp/ae/p14'); sys.path.insert(0,'/tmp/ae/p17'); sys.path.insert(0,'/tmp/ae/p19'); sys.path.insert(0,'/tmp/ae/p21'); sys.path.insert(0,'/tmp/ae/p23'); sys.path.insert(0,'/tmp/ae/p26'); sys.path.insert(0,'/tmp/ae/p28')
from lib import *
import rec, importlib, pickle, json
for _m in ('oliva','route1','myrtos','route2','petra','route3','kaliporto','thera','route4','arena','route5','aiolos','route6','delfos','route7','astra'):
    rec.TOWN[0]=_m; globals()[_m]=importlib.import_module(_m)
import restyle
import lib as _L
_ap=restyle.apply
def _apply(REC):
    out=_ap([b for b in REC if b.town not in ('route5','aiolos','route6','delfos','route7','astra')])
    for b in REC:
        if b.town=='route5': restyle.town_style(b,restyle.STYLE['kaliporto']); out.append((b.town,b.name))
    AST=dict(wall=[('stone_bricks',5),('andesite',2),('tuff_bricks',2),('cobblestone',1)],plinth=[('cobblestone',3),('mossy_cobblestone',1)],band='polished_andesite',
             slab='stone_brick_slab',eave='deepslate_tile_slab',corner='polished_deepslate',wood={'warped':'spruce','acacia':'spruce','spruce':'spruce','oak':'spruce'},pane=None)
    REP={'smooth_quartz_stairs':'stone_brick_stairs','smooth_quartz_slab':'stone_brick_slab','polished_diorite':'polished_andesite'}
    for b in REC:
        if b.town!='aiolos': continue
        restyle.town_style(b,AST)
        def fx(x,y,z,v,inside,edge):
            n=restyle.nm(v)
            if n in REP: E[(x,y,z)]=REP[n]+restyle.props(v)
        restyle.shell(b,fx)
        if b.name in ('aicenter','aimart'): restyle.hip_roof(b,*restyle.ROOF[b.name[2:]])
        else:
            restyle.GROOF=('deepslate_tile_stairs','deepslate_tiles','deepslate_tile_slab'); restyle.gable_roof(b,'stone_bricks')
            restyle.GROOF=('polished_granite_stairs','polished_granite','polished_granite_slab')
        out.append((b.town,b.name))
    DLS=dict(wall=[('calcite',5),('white_concrete',3),('smooth_quartz',2)],plinth=[('polished_diorite',3),('stone_bricks',1)],band='smooth_quartz',
             slab='purpur_slab',eave='purpur_slab',corner=None,wood={'warped':'crimson','acacia':'crimson','spruce':'dark_oak','oak':'dark_oak'},pane=None)
    for b in REC:
        if b.town!='delfos': continue
        restyle.town_style(b,DLS)
        if b.name in ('dlcenter','dlmart'): restyle.hip_roof(b,*restyle.ROOF[b.name[2:]])
        else:
            restyle.GROOF=('purpur_stairs','purpur_block','purpur_slab'); restyle.gable_roof(b,'calcite')
            restyle.GROOF=('polished_granite_stairs','polished_granite','polished_granite_slab')
        out.append((b.town,b.name))
    ASS=dict(wall=[('deepslate_bricks',4),('tuff_bricks',3),('stone_bricks',2),('polished_blackstone_bricks',1)],plinth=[('polished_blackstone_bricks',3),('cobbled_deepslate',1)],band='polished_deepslate',
             slab='deepslate_brick_slab',eave='red_nether_brick_slab',corner='polished_blackstone',wood={'warped':'dark_oak','acacia':'dark_oak','spruce':'dark_oak','oak':'dark_oak'},pane=None)
    for b in REC:
        if b.town!='astra': continue
        restyle.town_style(b,ASS)
        if b.name in ('ascenter','asmart'): restyle.hip_roof(b,*restyle.ROOF[b.name[2:]])
        else:
            restyle.GROOF=('red_nether_brick_stairs','red_nether_bricks','red_nether_brick_slab'); restyle.gable_roof(b,'deepslate_bricks')
            restyle.GROOF=('polished_granite_stairs','polished_granite','polished_granite_slab')
        out.append((b.town,b.name))
    return out
restyle.apply=_apply
_x=1; RS=restyle.apply(rec.REC); print('restyled',len(RS))
for n,c in aiolos.FLAGS:                       # 탑집 지붕 박공 끝 깃대 + 깃발
    b=B['ait'+n]; x0,z0,x1,z1=b.bbox(); zm=(z0+z1)//2; T=b.T
    assert restyle.nm(E.get((x0,T+5,zm),''))=='deepslate_tile_slab',(n,E.get((x0,T+5,zm)))
    E[(x0,T+5,zm)]='deepslate_tiles'; E[(x0,T+6,zm)]='spruce_fence'; E[(x0,T+7,zm)]='spruce_fence'; E[(x0,T+8,zm)]='spruce_fence'
    E[(x0-1,T+8,zm)]=c; E[(x0-1,T+7,zm)]=c
S(520,80,1049,'dark_oak_wall_sign[facing=south,waterlogged=false]'); BE[(520,80,1049)]=sign_be(['','체육관 입구','문 앞에 서세요',''])
connect(); bad=leafdist(); print('leaves far from log',len(bad))
for k in bad: del E[k]
for (x,y,z),b in list(E.items()):
    if '_leaves[' in b and 'persistent=false' in b and y==G(x,z)+1 and OCC[z,x]==2: del E[(x,y,z)]
bad=leafdist(); print('again',len(bad))
for k in bad: del E[k]
orph=[k for k,b in E.items() if b.endswith('[half=upper]') and E.get((k[0],k[1]-1,k[2]),'').split('[')[0]!=b.split('[')[0]]
for k in orph: del E[k]
print('orphan upper halves',len(orph))
pickle.dump((E,BE,TREES,{k:(v.bbox(),v.g,v.T) for k,v in B.items()}),open('/tmp/ae/p28/edits.pkl','wb'))
import lib
np.save('/tmp/ae/p28/hm.npy',lib.Hm); np.save('/tmp/ae/p28/occ.npy',OCC)
print(len(E),len(BE),len(TREES))
m=json.load(open('/tmp/ae/p21/meta.json'))
R6=route6
m['r6']=dict(path=R6.PATH,stoa=R6.STOA,gate=[R6.GXc,R6.GZc,R6.gh],spring=[R6.FX,R6.fg,R6.FZ],grass=R6.GRASS,chk=R6.CHK,treas={k:dict(g=v[0],bbox=v[1].bbox(),k=v[1].k) for k,v in R6.TREAS.items()},stoa_box=[R6.SX,R6.SZ,R6.SW,R6.SD,R6.sg])
DL=delfos
m['dl']=dict(plaza=DL.PC,gym=[DL.GX,DL.GZ,DL.GR],gym_door=DL.GYM_DOOR,gym_front=DL.GYM_FRONT,gym_g=DL.GYM_G,stamp=DL.STAMP,merchant=DL.MERCHANT,egate=DL.EGATE,ngate=DL.NGATE,center_heal=DL.CENTER_HEAL,center_pc=DL.CENTER_PC,temple=DL.TEMPLE,theater=DL.THEATER,tchk=DL.TCHK,houses=DL.HOUSES)
m['dlb']={k:dict(ox=v.ox,oz=v.oz,k=v.k,w=v.w,d=v.d,g=v.g,T=v.T,bbox=v.bbox(),door=v.p(v.cx,v.d)) for k,v in B.items() if getattr(v,'town',None)=='delfos'}
R7=route7
m['r7']=dict(path=R7.PATH,tholos=list(R7.TEMPLE7),sibyl=list(R7.SIBYL),pond=[R7.FX,R7.fg,R7.FZ],fossil=list(R7.FOSSIL),grass=R7.GRASS,chk=R7.CHK,prof=[R7.PROF[0],R7.PROF[-1]])
AS=astra
m['as']=dict(plaza=AS.PC,gym=[AS.GX,AS.GZ,AS.GR],gym_door=AS.GYM_DOOR,gym_front=AS.GYM_FRONT,gym_g=AS.GYM_G,stamp=AS.STAMP,merchant=AS.MERCHANT,wgate=AS.WGATE,ngate=AS.NGATE,center_heal=AS.CENTER_HEAL,center_pc=AS.CENTER_PC,houses=AS.HOUSES,gchk=AS.GCHK,box=[AS.WX0,AS.WZ0,AS.WX1,AS.WZ1])
m['asb']={k:dict(ox=v.ox,oz=v.oz,k=v.k,w=v.w,d=v.d,g=v.g,T=v.T,bbox=v.bbox(),door=v.p(v.cx,v.d)) for k,v in B.items() if getattr(v,'town',None)=='astra'}
json.dump(m,open('/tmp/ae/p28/meta.json','w'),ensure_ascii=False,default=int)
