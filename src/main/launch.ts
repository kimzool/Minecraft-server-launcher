// 게임 실행 — 바닐라 + Fabric 실행 정보로 명령을 조립하고 서버에 바로 접속(--quickPlayMultiplayer)합니다.
// 보안: 실행 명령(인자)에는 마인크래프트 토큰이 들어가므로 절대 로그에 그대로 쓰지 않습니다.
import { spawn, ChildProcess } from 'node:child_process';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import { McSession } from './auth/microsoft';
import { LAUNCHER, Paths } from './config';
import { JavaInfo } from './install/java';
import { mavenPath, rulesAllow } from './install/rules';
import { VersionJson } from './install/vanilla';
import { Settings } from './settings';
import { redact } from './util/logsafe';

export interface LaunchOptions {
  paths: Paths;
  version: VersionJson;      // mergeVersions(vanilla, fabric)
  vanillaId: string;         // 1.21.1 (본체 jar 위치)
  java: JavaInfo;
  session: McSession;
  settings: Settings;
  serverAddress?: string;    // 있으면 바로 접속
  launcherVersion: string;
}

function classpath(o: LaunchOptions): string[] {
  const cp: string[] = [];
  const seen = new Set<string>();
  for (const lib of o.version.libraries) {
    if (!rulesAllow(lib.rules)) continue;
    const rel = lib.downloads?.artifact?.path ?? (lib.downloads?.artifact || lib.url ? mavenPath(lib.name) : null);
    if (!rel) continue;
    const abs = path.join(o.paths.libraries, rel);
    if (!seen.has(abs)) { seen.add(abs); cp.push(abs); }
  }
  cp.push(path.join(o.paths.versions, o.vanillaId, `${o.vanillaId}.jar`));
  return cp;
}

/** 실행 인자 만들기 (테스트에서도 씀) */
export function buildArgs(o: LaunchOptions): { java: string; args: string[]; cwd: string } {
  const s = o.settings;
  const nativesDir = path.join(o.paths.versions, o.version.id, 'natives');
  fs.mkdirSync(nativesDir, { recursive: true });
  const sep = process.platform === 'win32' ? ';' : ':';
  const features: Record<string, boolean> = {
    is_demo_user: false,
    has_custom_resolution: !s.fullscreen,
    is_quick_play_multiplayer: !!o.serverAddress,
  };
  const vars: Record<string, string> = {
    auth_player_name: o.session.name,
    version_name: o.version.id,
    game_directory: o.paths.game,
    assets_root: o.paths.assets,
    assets_index_name: o.version.assetIndex?.id ?? o.version.assets ?? '',
    auth_uuid: o.session.uuid,
    auth_access_token: o.session.accessToken,
    clientid: '',
    auth_xuid: o.session.xuid ?? '',
    user_type: 'msa',
    version_type: LAUNCHER.displayName,
    resolution_width: String(s.width),
    resolution_height: String(s.height),
    natives_directory: nativesDir,
    launcher_name: 'kimzoolmon-launcher',
    launcher_version: o.launcherVersion,
    classpath: classpath(o).join(sep),
    classpath_separator: sep,
    library_directory: o.paths.libraries,
    quickPlayMultiplayer: o.serverAddress ?? '',
    quickPlayPath: path.join(o.paths.game, 'quickPlay', 'log.json'),
  };
  const fill = (a: string) => a.replace(/\$\{([a-zA-Z_]+)\}/g, (_, k) => vars[k] ?? '');
  const expand = (list: any[]): string[] => {
    const out: string[] = [];
    for (const a of list) {
      if (typeof a === 'string') out.push(fill(a));
      else if (a && rulesAllow(a.rules, features)) out.push(...(Array.isArray(a.value) ? a.value : [a.value]).map(fill));
    }
    return out;
  };

  const jvm: string[] = [`-Xmx${s.ramMB}M`, `-Xms${Math.min(1024, s.ramMB)}M`];
  if (o.version.logging?.client) {
    const f = path.join(o.paths.assets, 'log_configs', o.version.logging.client.file.id);
    jvm.push(o.version.logging.client.argument.replace('${path}', f));
  }
  jvm.push(...expand(o.version.arguments?.jvm ?? []));
  if (s.jvmArgs) jvm.push(...s.jvmArgs.split(/\s+/).filter(Boolean));

  const game = expand(o.version.arguments?.game ?? []);
  // quickPlay 는 기본 인자에 들어 있지만, 혹시 없으면 직접 추가
  if (o.serverAddress && !game.includes('--quickPlayMultiplayer')) game.push('--quickPlayMultiplayer', o.serverAddress);
  if (s.fullscreen) game.push('--fullscreen');

  return { java: process.platform === 'win32' ? o.java.javaw : o.java.java, args: [...jvm, o.version.mainClass, ...game], cwd: o.paths.game };
}

export interface GameProcess { child: ChildProcess; logFile: string; exited: Promise<number | null> }

export async function launchGame(o: LaunchOptions, log: (m: string) => void): Promise<GameProcess> {
  const { java, args, cwd } = buildArgs(o);
  await fsp.mkdir(cwd, { recursive: true });
  const logFile = path.join(o.paths.logs, 'game-output.log');
  const out = fs.createWriteStream(logFile, { flags: 'w' });
  // 실행 명령 자체는 기록하지 않음 (토큰 포함). 요약만 기록
  log(`게임 실행: ${o.version.id}, RAM ${o.settings.ramMB}MB, 서버 ${o.serverAddress ?? '없음'}`);
  const child = spawn(java, args, { cwd, windowsHide: false, stdio: ['ignore', 'pipe', 'pipe'] });
  const write = (b: Buffer) => out.write(redact(b.toString('utf8')));
  child.stdout?.on('data', write);
  child.stderr?.on('data', write);
  const exited = new Promise<number | null>(resolve => {
    child.on('error', e => { log(`게임 실행 실패: ${e.message}`); out.end(); resolve(-1); });
    child.on('exit', code => { out.end(); resolve(code); });
  });
  return { child, logFile, exited };
}
