# 에게아 3번 도로 + 도로 트레이너 2·3단계 팀

## 꺼진 동안 (재시작 필요)
1. r.1.2.mca → world\dimensions\cbv\aegea\region\ 교체. 지금 라이브(P5)를 그대로 품고, x 852 서쪽 블록 차이는 0이에요. entities·poi 의 r.1.2.mca 는 지우지 마세요.
2. cbv_aegea_people.zip 교체 (라이브 P5 팩 + 3번 도로: NPC 2, 트레이너 e_r3_* 6, 명소 1, 숨은 물건 h11·h12, 야생 aegea_r3).
3. cbv_aegea_tiers.zip 을 datapacks 에 새로 넣기 (1~3번 도로 13명 × _t2/_t3).
4. 리소스팩 keys2 위에 rp_add_aegea_r3.zip(6장)과 rp_add_aegea_tiers.zip(26장) 더하기. 같은 이름이 이미 있으면 그대로 둬도 돼요.
5. config\cbv\sight.json trainers 끝에 sight_aegea_add_p6.json 6줄. config\cbvcore\journal.json places 에 2줄, titles.json 에 1줄. tutor·merchant·regions 는 그대로.

## 켜진 뒤 콘솔
function cbv_aegea:myrtos/all → function cbv_aegea:petra/all → function cbv_aegea:route3/all → cbvcore reload
(r.1.2 를 다시 구워서 센터·명소 블록을 다시 놓으려고 앞의 둘도 돌려요)

## 기대값
기존 태그 그대로: epenpc 20, epeshop 4, epehid 3, estamp 6, etutor 3, emynpc 24, emyshop 6, emyhid 3, eolnpc 24.
새로: er3npc 2, er3hid 2, rctmod:trainer 태그 cbv.eroute3 6. 블록 cbv:aegea 914 79 1219 = light_blue_glazed_terracotta.

## /reload 만으로 되는 것
없다고 보는 게 안전해요. 땅 교체에는 재시작이 필요하고, 새 NPC 종류와 새 트레이너 파일도 재시작 뒤에 확실히 잡혀요.
config 줄(sight·journal·titles)만 미리 넣는 것은 cbvcore reload 로 돼요.

## 되돌리기
3번 도로만: function cbv_aegea:route3/all_undo. 단계 팀만: cbv_aegea_tiers.zip 빼고 재시작. 전부: 백업 복원.
