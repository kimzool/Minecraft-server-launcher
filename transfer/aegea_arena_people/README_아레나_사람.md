# 에게아 아레나시티 사람 팩 (P15)

지금 서버의 사람 팩(4번 도로까지) 위에 아레나 것만 더했어요. 바뀐 기존 파일은 스탬프대·기술 스승 함수(아레나 한 줄씩 추가)와 pack.mcmeta 뿐이에요.

## 들어간 것
- 주민 18명: 간호사, 점원, 체육관 안내원(관장은 경기장 손보는 중), 여관 주인, 도장 사범·수련생, 달리기 선수·심판(스타디온), 수련장 코치·씨름꾼, 석상 조각가, 항아리 장인, 빵집 주인, 올리브 농부, 광장 아이, 은퇴한 챔피언, 서문·동문 경비(6·5번 도로 공사 중 안내)
- 포켓몬센터 회복 기계·PC (906 83 632 / 907 83 637, 서쪽을 봄)
- 상점 3곳: 프렌들리숍 아레나점(검은띠 20000, 힘의머리띠 8000, 기념품 2), 아레나 도장(타우린·사포닌·알칼로이드 9800, 파워리스트 10000, 펀칭글러브 12000), 올림피아 빵집(먹을거리 4)
- 스탬프대 (874 83 646, 원반 투사 도장), 기술 스승 폴리데우케스(격투 기술, 832 83 633), 떠돌이 상인 자리(887 83 646)
- 사진 명소 3곳: 원형 경기장 정문, 스타디온 결승선, 팔라이스트라. 칭호 2개(경기장의 손님, 숨은 칭호 새벽의 출발선)
- 숨은 도구 3곳: 수련장 짚단 뒤(타우린), 스타디온 결승선 기둥 밑(선제공격손톱), 경기장 북쪽 벽 아래(기합의띠)
- 마을 야생 (흙벽돌 근처): makuhita(흔함), mankey(가끔), pancham(드묾, 낮), 27–31
- 체육관 안쪽(퍼즐·관장)은 다음 단계예요.

## 넣는 순서 (1224server)
1. pull. datapacks 의 cbv_aegea_people 를 이 zip(sha256.txt)으로 교체.
2. config: journal.json 에 journal_aegea_add_p15.json(places 4, advancements 1), titles.json 에 titles_aegea_add_p15.json 2줄 더하기. merchant.aegea.json, tutor.aegea.json 은 이 파일로 바꾸기. regions.json 의 에게아 줄은 regions_aegea_add_p15.json 으로 바꾸기(아레나 센터 추가). commit, push.
3. 재시작 (새 NPC 종류).
4. 콘솔 `function cbv_aegea:arena/all` 한 번 (스탬프대·스승은 다른 마을 것도 다시 놓지만 겹치지 않아요).
5. 확인:
   - `execute in cbv:aegea if entity @e[tag=cbv.earnpc]` → 18
   - `execute in cbv:aegea if entity @e[tag=cbv.earshop]` → 3, `@e[tag=cbv.earhid]` → 3
   - `execute in cbv:aegea if entity @e[tag=cbv.estamp.arena,type=minecraft:interaction]` → 1, `@e[tag=cbv.tutor.ae_arena]` → 1
   - `execute in cbv:aegea if block 906 83 632 cobblemon:healing_machine`
   - 강제 로딩 0, cbv_aegea 오류 0
6. 둘러보기: `function cbv_aegea:arena/tp` (남문), `arena/tp_center`, `arena/tp_gym`, `arena/tp_stadion`, `arena/tp_palaestra`.

## 되돌리기
`function cbv_aegea:arena/all_undo` 뒤 커밋 revert, 재시작. 함수 줄 수는 모두 몇백 줄이라 한도(65536)와 상관없어요.

## 시험 결과 (바닐라 1.21.1, maxCommandChainLength 65536, 아레나가 들어간 지도)
- 상점 3, 숨은 도구 3, 아레나 스탬프 1 놓임. 다시 실행해도 그대로(겹치지 않음). 되돌리면 0.
- 사진 명소 표식·등불 놓임, 되돌리면 원래 흙·공기. 실패 0.
- NPC·회복 기계·스승 놓기와 도구 주기는 Cobblemon 명령이라 바닐라에서 못 돌려요(지난 마을과 같은 틀).
