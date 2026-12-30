// 플레이어 설정 저장 (launcher/settings.json). 토큰은 여기 저장하지 않습니다 (5단계: OS 보안 저장소).
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { Paths } from './config';

export interface Settings {
  ramMB: number;
  width: number;
  height: number;
  fullscreen: boolean;
  jvmArgs: string;
  /** 켠 선택 모드 묶음. null 이면 manifest 기본값 사용 */
  enabledGroups: string[] | null;
  /** [변경] 설정을 저장할 때 화면에 보였던 묶음. 그 뒤 새로 생긴 기본 켜짐 묶음은 자동으로 켬 */
  seenGroups: string[] | null;
  /** 게임이 켜지면 런처 창 숨기기 */
  hideOnLaunch: boolean;
}

export function totalMemoryMB(): number { return Math.floor(os.totalmem() / 1048576); }

/** PC 메모리에 맞는 추천 RAM (코블몬 + 모드 기준) */
export function recommendedRamMB(total = totalMemoryMB()): number {
  if (total <= 6144) return 2560;
  if (total <= 8192 + 512) return 4096;
  if (total <= 16384 + 512) return 6144;
  return 8192;
}
/** 슬라이더 최대값: 운영체제용으로 최소 2GB 남김 */
export function maxRamMB(total = totalMemoryMB()): number {
  return Math.max(2048, Math.min(16384, Math.floor((total - 2048) / 512) * 512));
}

export function defaults(): Settings {
  return { ramMB: recommendedRamMB(), width: 1280, height: 720, fullscreen: false, jvmArgs: '', enabledGroups: null, seenGroups: null, hideOnLaunch: true };
}

const file = (p: Paths) => path.join(p.launcherData, 'settings.json');

export async function loadSettings(p: Paths): Promise<Settings> {
  try { return sanitize({ ...defaults(), ...JSON.parse(await fs.readFile(file(p), 'utf8')) }); }
  catch { return defaults(); }
}

export async function saveSettings(p: Paths, s: Partial<Settings>): Promise<Settings> {
  const merged = sanitize({ ...(await loadSettings(p)), ...s });
  await fs.mkdir(p.launcherData, { recursive: true });
  await fs.writeFile(file(p), JSON.stringify(merged, null, 2));
  return merged;
}

function sanitize(s: Settings): Settings {
  const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, Math.round(Number(n) || lo)));
  return {
    ramMB: clamp(s.ramMB, 1024, maxRamMB()),
    width: clamp(s.width, 640, 7680),
    height: clamp(s.height, 480, 4320),
    fullscreen: !!s.fullscreen,
    // 위험한 인자는 막음: 다른 jar 실행, 에이전트 주입 등
    jvmArgs: cleanJvmArgs(String(s.jvmArgs || '')),
    enabledGroups: Array.isArray(s.enabledGroups) ? s.enabledGroups.map(String) : null,
    seenGroups: Array.isArray(s.seenGroups) ? s.seenGroups.map(String) : null,
    hideOnLaunch: s.hideOnLaunch !== false,
  };
}

/** 위험하거나 런처 설정과 겹치는 Java 인자 제거 (다른 jar 실행, 에이전트 주입, 메모리 중복 지정) */
function cleanJvmArgs(raw: string): string {
  const out: string[] = [];
  const parts = raw.split(/\s+/).filter(Boolean);
  for (let i = 0; i < parts.length; i++) {
    const a = parts[i];
    if (/^-(jar|cp|classpath|-class-path)$/i.test(a)) { i++; continue; } // 값까지 함께 제거
    if (/^-(javaagent|agentlib|agentpath)\b/i.test(a) || /^-Xm[sx]/i.test(a)) continue;
    out.push(a);
  }
  return out.join(' ').slice(0, 1000);
}
