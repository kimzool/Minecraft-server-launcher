// 설정 읽기 — .env 파일에서 값을 가져와요.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const envFile = path.join(ROOT, '.env');
if (fs.existsSync(envFile)) {
  if (typeof process.loadEnvFile !== 'function') {
    console.error('✖ Node.js 가 너무 오래됐어요. https://nodejs.org 에서 LTS(22 이상)를 설치해 주세요.');
    process.exit(1);
  }
  process.loadEnvFile(envFile);
}

const env = (k, d = '') => (process.env[k] ?? '').trim() || d;
const list = (k, d) => env(k, d).split(',').map((s) => s.trim()).filter(Boolean);

export const config = {
  token: env('DISCORD_TOKEN'),
  clientId: env('CLIENT_ID'),
  guildId: env('GUILD_ID'),
  mcName: env('MC_SERVER_NAME', '김줄몬'),
  mcAddress: env('MC_SERVER_ADDRESS', 'kimzool.r-e.kr'),
  staffRoles: list('STAFF_ROLES', '서버장,관리자,건축팀,개발팀'),
  everyoneRoles: list('EVERYONE_ROLES', '서버장,관리자'),
  channels: {
    notice: { id: env('CHANNEL_NOTICE_ID'), match: '공지사항' },
    patch: { id: env('CHANNEL_PATCH_ID'), match: '패치노트' },
    region: { id: env('CHANNEL_REGION_ID'), match: '지방-소식' },
    event: { id: env('CHANNEL_EVENT_ID'), match: '이벤트' },
    log: { id: env('CHANNEL_LOG_ID'), match: '봇-기록' },
    prereg: { id: env('CHANNEL_PREREG_ID'), match: '사전예약' },
    mcchat: { id: env('CHANNEL_MCCHAT_ID'), match: '마크-채팅' },
    status: { id: env('CHANNEL_STATUS_ID'), match: '서버-상태' },
  },
  notifyRoles: { notice: '공지 알림', event: '이벤트 알림' },
  newsPath: env('NEWS_JSON_PATH'),
  newsGitPush: env('NEWS_GIT_PUSH', 'false').toLowerCase() === 'true',
  logoUrl: env('LOGO_URL', 'https://raw.githubusercontent.com/kimzool/minecraft-server-launcher/main/renderer/assets/kimzoolmon-logo.png'),
  dataDir: path.join(ROOT, 'data'),
  // 마크 서버 연결 (비워 두면 꺼져요)
  mc: {
    logPath: env('MC_LOG_PATH'),             // 서버의 logs\latest.log
    consoleFile: env('MC_CONSOLE_FILE'),     // run_server.py 옆 console_in.txt (RCON 대신)
    rconHost: env('RCON_HOST', '127.0.0.1'),
    rconPort: Number(env('RCON_PORT', '25575')),
    rconPassword: env('RCON_PASSWORD'),
  },
};

export function checkConfig() {
  const missing = ['token', 'clientId', 'guildId'].filter((k) => !config[k]);
  if (missing.length) {
    const names = { token: 'DISCORD_TOKEN', clientId: 'CLIENT_ID', guildId: 'GUILD_ID' };
    console.error(`✖ .env 파일에 ${missing.map((k) => names[k]).join(', ')} 값이 없어요. 사용 설명서 3번을 봐 주세요.`);
    process.exit(1);
  }
  if (config.logoUrl && !config.logoUrl.startsWith('https://')) config.logoUrl = '';
}
