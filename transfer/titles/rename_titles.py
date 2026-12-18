import json,sys,collections
src,dst=sys.argv[1],sys.argv[2]
names={
"first_step":"✧ 새벽을 연 여행자","first_friend":"❀ 첫 번째 인연","stamp_starter":"✎ 첫 도장의 주인","view_finder":"◈ 풍경 사냥꾼",
"doldam_badge":"⛏ 돌담을 무너뜨린 자","mulbora_friend":"≈ 물보라를 가른 자","hanul_guide":"✪ 한울의 나침반","road_walker":"➶ 끝없는 길의 방랑자",
"hanul_painter":"◈ 한울을 담은 화가","four_badges":"✦ 반환점을 돈 도전자","shiny_friend":"✧ 이색의 행운아","lighthouse_light":"⚓ 꺼진 등불의 수호자",
"scarecrow_friend":"✿ 들녘의 파수꾼","starlight_keeper":"★ 별빛 수호자","ember_keeper":"☄ 불씨 수호자","deul_regular":"✿ 들녘의 해결사",
"star_friend":"☆ 별에 이름을 준 자","sky_regular":"☾ 하늘타워의 해결사","crater_stander":"♨ 분화구를 내려다본 자","spring_regular":"♨ 온천의 신선",
"fire_regular":"☄ 불씨섬의 해결사","canyon_walker":"⛏ 낙석을 뚫은 자","sea10_angler":"⚓ 앞바다의 강태공","bawi_regular":"⛰ 바위골의 해결사",
"bo_companion":"❖ 보따리의 단짝","eight_badges":"♛ 한울의 정복자","hanul_complete":"♛ 한울의 전설","rain_lighthouse":"☂ 빗속의 등대지기",
"dawn_watcher":"☀ 여명의 목격자","night_gardener":"☾ 한밤의 정원사","star_counter":"★ 밤하늘 관측자","bridge_crosser":"☾ 달빛 다리의 나그네",
"cliff_night":"☁ 밤바람을 탄 자"}
d=json.load(open(src,encoding='utf-8'),object_pairs_hook=collections.OrderedDict)
seen=set()
for t in d['titles']:
    if t['id'] in names: t['name']=names[t['id']]; seen.add(t['id'])
missing=set(names)-seen
assert not missing, missing
others=[t['id'] for t in d['titles'] if t['id'] not in names]
d['_설명']=d['_설명']+' 칭호별 색: "color": "#RRGGBB" 또는 "gradient": ["#...","#..."], "bold": true/false (없으면 등급 기본값). effects: 등급별 효과 설정.'
fx=collections.OrderedDict([
 ("_설명","효과. legend_gradient: 전설급 칭호 글자 그라데이션 색. aura: 희귀·전설급 칭호를 단 사람 주변 반짝임(본인은 /칭호 오라 끄기). aura_off_dims: 오라가 꺼지는 월드. legend_join_announce: 전설급을 단 사람 접속 알림. legend_earn_broadcast: 전설급을 얻으면 전체 알림. earn_burst: 획득 순간 파티클."),
 ("legend_gradient",["#FFE259","#FFA751"]),("legend_bold",True),("aura",True),("aura_off_dims",["cbv:hanul_gym"]),
 ("legend_join_announce",True),("legend_earn_broadcast",True),("earn_burst",True)])
out=collections.OrderedDict()
for k,v in d.items():
    out[k]=v
    if k=='menu_slot': out['effects']=fx
if 'effects' not in out: out['effects']=fx
json.dump(out,open(dst,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('renamed',len(seen),'untouched',others)
