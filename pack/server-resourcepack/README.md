# 서버 리소스팩

`cbv_msd_priority.zip`: Complete Cobblemon Collection(CCC)이 Mega Showdown의 포켓몬 모델 파일(99종, 739개)을 같은 경로로 덮어써서
버드렉스 흑마/백마, 메가진화, 원시회귀 같은 폼이 기본 모델로 보이는 문제를 막습니다. 겹치는 파일만 Mega Showdown 판으로 되돌리고,
Mega Showdown이 쓰는 종에 CCC만 추가한 리졸버 34개는 빈 리졸버로 덮습니다.

- 서버 `server.properties` 의 `resource-pack` 으로 내려보냅니다 (서버 리소스팩은 모드 리소스보다 위에 쌓임)
- 에셋 출처: Mega Showdown (Yajat Kaul 외), CC BY-NC-SA 4.0. 비상업 서버에서만 씁니다. 자세한 내용은 zip 안 CREDITS.txt

`kimzoolmon_server_1.zip`: 위 파일의 내용에 김줄몬 화면 꾸미기(포켓몬 도감 디자인)를 더한 팩입니다. 메뉴 틀(글꼴 `cbv:gui`), 메뉴 아이콘, 인벤토리·상자·버튼·단축바가 들어 있습니다.

- cbvcore 1.8.70부터 `config/cbvcore/pack.json` 의 `url` 과 `sha1` 로 내려보냅니다. `server.properties` 는 고치지 않습니다. 그래서 `cbv_msd_priority.zip` 은 지우지 마세요
- 고칠 때는 파일 이름의 번호를 올려 새 파일로 올리고, `pack.json` 의 `url` 과 `sha1` 을 함께 바꿉니다
- 그림은 `tools/` 의 파이썬으로 만듭니다. 바탕이 되는 바닐라 텍스처는 저장소에 넣지 않았습니다
