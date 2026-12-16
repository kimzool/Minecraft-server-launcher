# 김줄몬 런처

김줄몬 서버(kimzool.r-e.kr) 전용 마인크래프트 런처입니다. [여행 떠나기] 버튼 하나로 Java 21, Minecraft 1.21.1, Fabric 0.20.1, 서버 모드를 자동으로 설치·업데이트합니다.

## 받기 (플레이어)

[Releases](../../releases) 에서 `kimzoolmon-launcher-win-x64.zip` 을 받아 압축을 풀고 `Kimzoolmon.exe` 를 실행하세요.
처음 실행할 때 "Windows의 PC 보호" 창이 뜨면 [추가 정보] → [실행]을 누르세요 (아직 코드 서명 전이라 뜨는 경고입니다).

현재 시험판: Microsoft 로그인 → 설치·업데이트 → 게임 실행 → 서버 바로 접속까지 들어 있습니다. 로그인은 Mojang의 앱 승인이 끝나야 실제로 됩니다.

## 이 저장소의 파일

| 경로 | 내용 |
|---|---|
| `pack/manifest.json` | 모드팩 목록. 런처가 실행될 때마다 이 파일을 읽어 모드를 맞춥니다 |
| `news.json` | 런처 홈·여행 소식에 뜨는 공지 |
| `src/`, `renderer/` | 런처 소스 (Electron + TypeScript) |
| `tools/make-manifest.mjs` | 모드 폴더로 manifest 만들기 (관리자) |
| `tools/post-news.mjs` | 디스코드 + news.json 공지 올리기 (관리자) |
| `docs/` | 단계별 기획·설명 문서 |

## 관리자: 모드팩 갱신

```
npm run manifest -- --src pack-src --out dist --version 2026.12.20-1 --server-name 김줄몬 --server-address kimzool.r-e.kr
```
만든 `dist/manifest.json` 을 이 저장소의 `pack/manifest.json` 에 덮어쓰고 커밋·푸시하면 플레이어 런처가 다음 실행 때 반영합니다.
모드는 Modrinth 공식 주소에서 받으므로 이 저장소에 jar 파일을 올리지 않습니다.

## 개발

```
npm install
npm start
```

로고와 홈 그림은 김줄 님이 직접 그렸습니다. 포켓몬·닌텐도·Mojang의 공식 로고나 이미지는 쓰지 않습니다.
