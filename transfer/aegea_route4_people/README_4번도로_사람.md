# 에게아 4번 도로 · 옛 수로길 사람 팩 (P14)

지금 서버의 사람 팩(테라 안내원 대사 고친 판) 위에 4번 도로 것만 더했어요. 다른 파일은 그대로예요(pack.mcmeta 설명만 바뀜).

## 들어간 것
- 트레이너 5명 (배지 4개 다음 길, 1단계 Lv.30–33, 2단계 Lv.64–66, 3단계 Lv.85–87). 다음 체육관이 격투라 격투 쪽을 많이 넣었어요.
  - 검은띠 밀론 (1046 76 930): timburr 31, mienfoo 32
  - 피크닉 소녀 조이 (1016 80 826): skwovet 30, minccino 31, mudbray 31
  - 화가 아펠레스 (984 81 850): smeargle 32, sinistea 31
  - 격투소녀 탈리아 (964 77 782): meditite 31, tyrogue 31, riolu 32
  - 신사 멘토르 (936 81 731): bronzor 32, mudsdale 33
  - 2·3단계 팀은 review_r4_tiers.txt. 기술은 모두 Cobblemon 데이터로 배울 수 있는지 확인했어요.
- 길가 사람 3명: 수도교 관리인 니코디모스(쉼터), 샘물 신전의 무녀 히알레(천공산 얼음 거인 단서, 표지판 없음), 물탱크 탑의 짐꾼 팜필로스
- 숨은 도구 3곳: 무너진 아치 돌무더기(검은띠), 물탱크 탑 배수구(신비의물방울), 쉼터 뒤 풀숲(고급상처약 2)
- 사진 명소 1곳: 샘물 신전 (959 79 745), 숨은 칭호 "☾ 수로의 달빛"(밤에 신전 앞)
- 야생 (cbv:aegea_r4, 풀숲 위): mudbray·skwovet·minccino(흔함, 26–29), mienfoo·timburr·murkrow(밤)(가끔, 27–29), riolu(낮)·bronzor(드묾, 28–30)
- 풀숲 5곳 중 2곳이 들판 바이옴에 걸쳐 있어서, 풀숲 칸 22개(4×4)만 바이옴을 4번 도로로 바꿔요. "지금 들판인 칸만" 바꾸고, 되돌리면 그 칸만 들판으로 돌아가요.

## 넣는 순서 (1224server)
1. pull. datapacks 의 cbv_aegea_people 를 이 zip(sha256 은 sha256.txt)으로 교체.
2. 리소스팩에 rp_add_aegea_r4.zip 의 그림 15개(assets/rctmod/textures/trainers/single/e_r4_*.png)를 더해요.
3. config: sight.json 의 trainers 끝에 sight_aegea_add_p14.json 5줄, journal.json 의 places 에 journal_aegea_add_p14.json 2줄, titles.json 의 titles 에 titles_aegea_add_p14.json 1줄을 더해요. commit, push.
4. 재시작 (새 NPC·트레이너 종류).
5. 콘솔 `function cbv_aegea:route4/all` 한 번.
6. 확인 (모두 통과해야 해요):
   - `execute in cbv:aegea if entity @e[tag=cbv.er4npc]` → 3
   - `execute in cbv:aegea if entity @e[tag=cbv.er4hid]` → 3
   - `execute in cbv:aegea if entity @e[tag=cbv.eroute4]` → 5
   - `execute in cbv:aegea if block 959 78 745 minecraft:light_blue_glazed_terracotta`
   - `execute in cbv:aegea positioned 965 78 797 if biome ~ ~ ~ cbv:aegea_r4`
   - 강제 로딩 0, cbv_aegea 오류 0
7. 둘러보기: `function cbv_aegea:route4/tp` (칼리포르토 북문), `route4/tp_spring`, `route4/tp_end`.

## 되돌리기
`function cbv_aegea:route4/all_undo` (사람·트레이너·숨은 도구·사진 명소 표식·바이옴 칸 되돌림) 뒤 커밋 revert, 재시작.

## 시험 결과 (바닐라 1.21.1, 4번 도로가 들어간 지도)
- 숨은 도구 3개 놓임, 다시 실행해도 3개(겹치지 않음), 되돌리면 0.
- 사진 명소 표식·등불 놓임, 되돌리면 원래 흙·공기.
- 바이옴 22칸: 처음 모두 들판 → 4번 도로 → 되돌리면 모두 들판. 실패 0.
- NPC·트레이너 놓기와 도구 주기는 Cobblemon·RCT 명령이라 바닐라에서는 못 돌려요(3번 도로와 같은 틀).
