# 에게아 중요 퀘스트 「테라스탈 오브」

## 이야기
- 시작: 페트라 고고학 박물관의 발굴 조수 마리오스 (723.5 91 1234.5). 배지 1개부터 열려요.
- 테라 결정 조각 세 개를 차례로 찾아요. 각 조각은 사진 명소 표식 위에 있어요.
  1. 아크로폴리스 신전 앞 (774.5 94 1189.5)
  2. 원형 극장 무대 (809.5 91 1293.5)
  3. 3번 도로 바다 전망 절벽 (914.5 80 1219.5)
- 끝: 마리오스에게 돌아가면 박물관장 아테나가 조각을 테라스탈 오브로 다듬어 줘요.
  - 보상: mega_showdown:tera_orb 1개, 3,000 코블달러.
  - 마지막 대사와 화면 제목에서 "액세서리 칸에 끼워야 쓸 수 있다"고 안내해요.
- 변수 kq_tera: "" → asked → c1 → c2 → c3 → done.

## 파일
- quest.aegea.json → config\cbvcore\quest.aegea.json (새 파일)
  - region "aegea", dims ["cbv:aegea"], badge_objective "cbv.ebadges", chapters 비어 있음.
  - sides 하나 ("tera"), "kind": "key".
  - texts에 에게아용 not_started, no_more 문구를 넣었어요.
- cbv_aegea_story.zip → 데이터팩 (새 파일)
  - story/tag: 10초마다 마리오스에게 cbv.q.ek_marios 태그를 붙이고, 결정 자리 interaction 3개를 놓아요(겹치면 하나만 남김).
  - story/undo: interaction 3개 지우기, 반복 멈추기, 태그 떼기.

## 넣는 법
1. cbvcore 1.8.37과 같은 재시작에 넣어요. 그 전에 넣으면 사이드 이야기로 보여요.
2. 새 NPC 클래스가 없으니 데이터팩을 넣고 quest를 다시 읽는 것만으로도 돼요.

## 되돌리기
1. `function cbv_aegea:story/undo`를 실행해요.
2. cbv_aegea_story.zip과 config\cbvcore\quest.aegea.json을 빼요.
3. /reload 해요.

## 시험 (바닐라 서버)
- 결정 자리 3곳 모두 interaction 생김, 서 있는 칸은 공기, 아래 바닥 있음, 사진 명소 타일 있음.
- tag를 두 번 돌려도 3개 그대로, undo 뒤 0개.
- 대화 8개, 이벤트 5개, 모든 상태(6개)에 대화가 이어지는지 생성기에서 검사.
- 아직 못 한 것: Cobblemon 서버에서 대화와 보상(오브 지급) 실제 확인.
