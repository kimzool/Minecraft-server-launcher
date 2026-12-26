# 서버 리소스팩

`cbv_msd_priority.zip`: Complete Cobblemon Collection(CCC)이 Mega Showdown의 포켓몬 모델 파일(99종, 739개)을 같은 경로로 덮어써서
버드렉스 흑마/백마, 메가진화, 원시회귀 같은 폼이 기본 모델로 보이는 문제를 막습니다. 겹치는 파일만 Mega Showdown 판으로 되돌리고,
Mega Showdown이 쓰는 종에 CCC만 추가한 리졸버 34개는 빈 리졸버로 덮습니다.

- 서버 `server.properties` 의 `resource-pack` 으로 내려보냅니다 (서버 리소스팩은 모드 리소스보다 위에 쌓임)
- 에셋 출처: Mega Showdown (Yajat Kaul 외), CC BY-NC-SA 4.0. 비상업 서버에서만 씁니다. 자세한 내용은 zip 안 CREDITS.txt

`kimzoolmon_server_3.zip`: cbvcore 1.8.73과 함께 쓰는 팩입니다. `kimzoolmon_server_2.zip` 에 몬스터볼 체력, 나무열매 배고픔, 경험치 줄, 비와 눈, 해와 달, 구름, 위쪽 도감 띠(글꼴 `cbv:board`)를 더하고 Better Leaves(MIT)와 Wild Vanilla(CC BY 4.0)의 일부를 넣었습니다. 출처는 zip 안 CREDITS_SCENERY.txt. 만드는 순서는 `pack.py`, `hud.py`, `merge.py kimzoolmon_server_2.zip <결과>` 입니다.

`kimzoolmon_server_2.zip`: cbvcore 1.8.71부터 쓴 팩입니다. `cbv_msd_priority_r28.zip`(메가쇼다운 모델, 배지, 병뚜껑, 전설 열쇠, 트레이너 그림)에 김줄몬 화면 꾸미기(포켓몬 도감 디자인)를 더했습니다. `kimzoolmon_server_1.zip` 은 r28이 아닌 옛 팩에 합쳐서 배지와 열쇠 그림이 빠진 판이라 쓰지 않습니다. 메뉴 틀(글꼴 `cbv:gui`), 메뉴 아이콘, 인벤토리·상자·버튼·단축바가 들어 있습니다.

- cbvcore 1.8.70부터 `config/cbvcore/pack.json` 의 `url` 과 `sha1` 로 내려보냅니다. `server.properties` 는 고치지 않습니다. 그래서 `cbv_msd_priority.zip` 은 지우지 마세요
- 고칠 때는 파일 이름의 번호를 올려 새 파일로 올리고, `pack.json` 의 `url` 과 `sha1` 을 함께 바꿉니다
- 그림은 `tools/` 의 파이썬으로 만듭니다. 바탕이 되는 바닐라 텍스처는 저장소에 넣지 않았습니다
- 새 파일을 더할 때는 반드시 지금 `pack.json` 의 `url` 에 있는 팩 위에 `tools/merge.py` 로 합칩니다. 이 폴더의 `cbv_msd_priority.zip` 은 옛 판입니다
