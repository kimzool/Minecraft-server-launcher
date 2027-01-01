// 런처 기본 설정. 서버 이름·주소·manifest 주소가 정해지면 여기만 바꾸면 됩니다.
import os from 'node:os';
import path from 'node:path';

export const LAUNCHER = {
  /** 화면에 보이는 이름 */
  displayName: '김줄몬',
  /** 플레이어 PC 폴더 이름 — 기존 마인크래프트(.minecraft)와 분리 (%APPDATA%\\Kimzoolmon) */
  folderName: 'Kimzoolmon',
  minecraft: '1.21.1',
  fabricLoader: '0.20.1',
  javaMajor: 21,
  /** 서버에 올려 둔 manifest.json 주소 (정해지면 입력) */
  manifestUrl: process.env.CBV_MANIFEST_URL || 'https://raw.githubusercontent.com/kimzool/Minecraft-server-launcher/main/pack/manifest.json',
  /** 공지 파일 (GitHub 저장소의 news.json raw 주소, 저장소가 정해지면 입력) */
  newsUrl: process.env.CBV_NEWS_URL || 'https://raw.githubusercontent.com/kimzool/Minecraft-server-launcher/main/news.json',
  /** 디스코드 초대 링크 (화면의 [디스코드] 버튼) */
  discordUrl: 'https://discord.gg/Heg7TjZtzd',
  /** 서버 주소. manifest 의 server.address 가 있으면 그쪽이 우선 */
  serverAddress: 'hyeophap.com',
  /** [변경] 예전 접속 주소. 런처가 넣어 둔 목록 항목을 새 주소로 옮길 때 씀 */
  legacyServerAddresses: ['kimzool.r-e.kr', 'kimzool.r-e.kr:50440'],
};

/** 런처 루트 폴더: Windows %APPDATA%\Cobbleverse, macOS ~/Library/Application Support/Cobbleverse, Linux ~/.local/share/cobbleverse */
export function defaultRoot(): string {
  if (process.env.CBV_ROOT) return path.resolve(process.env.CBV_ROOT);
  const home = os.homedir();
  switch (process.platform) {
    case 'win32': return path.join(process.env.APPDATA || path.join(home, 'AppData', 'Roaming'), LAUNCHER.folderName);
    case 'darwin': return path.join(home, 'Library', 'Application Support', LAUNCHER.folderName);
    default: return path.join(process.env.XDG_DATA_HOME || path.join(home, '.local', 'share'), LAUNCHER.folderName.toLowerCase());
  }
}

export interface Paths {
  root: string;
  runtime: string;    // Java 런타임
  shared: string;     // versions / libraries / assets
  versions: string;
  libraries: string;
  assets: string;
  game: string;       // --gameDir
  launcherData: string;
  logs: string;
}

export function makePaths(root = defaultRoot()): Paths {
  const shared = path.join(root, 'shared');
  return {
    root,
    runtime: path.join(root, 'runtime'),
    shared,
    versions: path.join(shared, 'versions'),
    libraries: path.join(shared, 'libraries'),
    assets: path.join(shared, 'assets'),
    game: path.join(root, 'game'),
    launcherData: path.join(root, 'launcher'),
    logs: path.join(root, 'launcher', 'logs'),
  };
}
