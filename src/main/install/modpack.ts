// 모드팩 동기화
// 서버의 manifest.json 과 플레이어 게임 폴더를 비교해서
//   - 새 모드 추가 / 바뀐 모드 업데이트 / manifest 에서 빠진 모드 삭제
//   - 선택 모드: 꺼진 묶음은 mods-disabled/ 로 옮김 (다시 켤 때 재다운로드 없음)
//   - 설정 파일: policy "once" 는 처음 한 번만, "always" 는 항상 서버 값
//   - 플레이어가 직접 넣은 모드·리소스팩·셰이더는 지우지 않음 (모드는 경고만)
import fs from 'node:fs/promises';
import path from 'node:path';
import { downloadAll, fetchJson, FileTask, hashFile, ProgressFn } from './download';

export interface ManifestFile {
  path: string;
  size: number;
  hashes: { sha1?: string; sha512: string };
  type: 'mod' | 'config' | 'resourcepack' | 'shaderpack';
  required: boolean;
  optionalGroup?: string;
  policy?: 'once' | 'always';
  downloads: string[];
}
export interface Manifest {
  schema: number;
  packVersion: string;
  minecraft: string;
  loader: { type: 'fabric'; version: string };
  java: { major: number };
  server: { name: string; address: string | null; /** [변경] 디스코드 초대 주소 (없으면 런처 기본값) */ discord?: string };
  optionalGroups: { id: string; name: string; description: string; default: boolean }[];
  files: ManifestFile[];
}

interface InstalledState {
  packVersion: string;
  /** 런처가 설치한 파일 (game 폴더 기준 경로 → sha512) */
  files: Record<string, string>;
  /** 한 번이라도 넣어 준 "once" 설정 파일 */
  configsPlaced: string[];
}

export interface SyncResult {
  packVersion: string;
  downloaded: number;
  removed: string[];
  disabled: string[];
  enabled: string[];
  unknownMods: string[];
}

const STATE_FILE = '.cbv-installed.json';
const ALLOWED_ROOTS = ['mods/', 'config/', 'resourcepacks/', 'shaderpacks/'];
const ALLOWED_SINGLE = ['options.txt'];

/** manifest 경로가 게임 폴더 밖으로 나가거나 엉뚱한 곳을 가리키지 않는지 확인 */
export function safeRel(p: string): string {
  const norm = path.posix.normalize(p.replace(/\\/g, '/'));
  if (norm.startsWith('/') || norm.startsWith('../') || norm.includes('/../') || /^[A-Za-z]:/.test(norm) || norm === '..')
    throw new Error(`manifest 에 허용되지 않는 경로가 있어요: ${p}`);
  if (!ALLOWED_ROOTS.some(r => norm.startsWith(r)) && !ALLOWED_SINGLE.includes(norm))
    throw new Error(`manifest 경로는 mods/, config/, resourcepacks/, shaderpacks/, options.txt 만 쓸 수 있어요: ${p}`);
  return norm;
}

export function validateManifest(m: any): Manifest {
  if (!m || m.schema !== 1) throw new Error('manifest 형식(schema)이 이 런처와 맞지 않아요. 런처를 업데이트해 주세요.');
  if (!Array.isArray(m.files)) throw new Error('manifest 에 files 목록이 없어요.');
  for (const f of m.files) {
    safeRel(f.path);
    if (!f.hashes?.sha512 || !/^[0-9a-f]{128}$/i.test(f.hashes.sha512)) throw new Error(`해시가 없는 파일이 있어요: ${f.path}`);
    if (!Array.isArray(f.downloads) || f.downloads.some((u: string) => !u.startsWith('https://')))
      throw new Error(`HTTPS 가 아닌 다운로드 주소가 있어요: ${f.path}`);
  }
  return m as Manifest;
}

export async function loadManifest(urlOrFile: string): Promise<Manifest> {
  const raw = urlOrFile.startsWith('https://') ? await fetchJson(urlOrFile) : JSON.parse(await fs.readFile(urlOrFile, 'utf8'));
  return validateManifest(raw);
}

async function readState(gameDir: string): Promise<InstalledState> {
  try { return JSON.parse(await fs.readFile(path.join(gameDir, STATE_FILE), 'utf8')); }
  catch { return { packVersion: '', files: {}, configsPlaced: [] }; }
}
async function writeState(gameDir: string, s: InstalledState) {
  const tmp = path.join(gameDir, STATE_FILE + '.tmp');
  await fs.writeFile(tmp, JSON.stringify(s, null, 2));
  await fs.rename(tmp, path.join(gameDir, STATE_FILE));
}
const exists = (p: string) => fs.access(p).then(() => true, () => false);

/** 꺼진 선택 모드는 mods/ 대신 mods-disabled/ 에 둡니다. */
function placeOf(f: ManifestFile, enabled: Set<string>): string {
  const rel = safeRel(f.path);
  if (f.type === 'mod' && f.optionalGroup && !enabled.has(f.optionalGroup)) return 'mods-disabled/' + rel.slice('mods/'.length);
  return rel;
}

export function defaultEnabledGroups(m: Manifest): string[] {
  return m.optionalGroups.filter(g => g.default).map(g => g.id);
}

/** 0.2.6 까지 설정 화면에 있던 묶음. seenGroups 가 없는 예전 설정은 이것만 본 것으로 침 */
const LEGACY_SEEN_GROUPS = ['pkey', 'shader'];
/**
 * [변경] 켤 선택 묶음을 정함. 설정을 저장한 적이 없으면 기본값.
 * 저장한 적이 있으면 그 선택을 지키되, 그 뒤 새로 생긴 "기본 켜짐" 묶음은 켬.
 */
export function resolveEnabledGroups(m: Manifest, enabled: string[] | null, seen: string[] | null): string[] {
  if (!enabled) return defaultEnabledGroups(m);
  const seenSet = new Set(seen ?? LEGACY_SEEN_GROUPS);
  const out = new Set(enabled);
  for (const g of m.optionalGroups) if (g.default && !seenSet.has(g.id)) out.add(g.id);
  return [...out];
}

export async function syncModpack(gameDir: string, manifest: Manifest, enabledGroups: string[], onProgress?: ProgressFn): Promise<SyncResult> {
  await fs.mkdir(gameDir, { recursive: true });
  const state = await readState(gameDir);
  const enabled = new Set(enabledGroups);
  const result: SyncResult = { packVersion: manifest.packVersion, downloaded: 0, removed: [], disabled: [], enabled: [], unknownMods: [] };

  const wanted = new Map<string, ManifestFile>(); // 최종 위치 → 파일
  const tasks: FileTask[] = [];
  const configsPlaced = new Set(state.configsPlaced);

  for (const f of manifest.files) {
    const place = placeOf(f, enabled);
    const abs = path.join(gameDir, ...place.split('/'));

    if (f.type === 'config' && (f.policy ?? 'once') === 'once') {
      // 처음 한 번만: 이미 넣었거나, 플레이어 파일이 있으면 건드리지 않음
      if (configsPlaced.has(place) || await exists(abs)) { configsPlaced.add(place); continue; }
      configsPlaced.add(place);
      tasks.push({ urls: f.downloads, dest: abs, size: f.size, sha512: f.hashes.sha512 });
      continue;
    }

    wanted.set(place, f);
    // 선택 모드를 켜고 끌 때: 반대쪽 폴더에 같은 파일이 있으면 옮기기만 함
    if (f.type === 'mod' && f.optionalGroup) {
      const other = place.startsWith('mods-disabled/') ? 'mods/' + place.slice('mods-disabled/'.length) : 'mods-disabled/' + place.slice('mods/'.length);
      const otherAbs = path.join(gameDir, ...other.split('/'));
      if (!(await exists(abs)) && await exists(otherAbs) && (await hashFile(otherAbs, 'sha512')) === f.hashes.sha512) {
        await fs.mkdir(path.dirname(abs), { recursive: true });
        await fs.rename(otherAbs, abs);
        (place.startsWith('mods-disabled/') ? result.disabled : result.enabled).push(path.basename(place));
      }
    }
    tasks.push({ urls: f.downloads, dest: abs, size: f.size, sha512: f.hashes.sha512 });
  }

  // 1) 받기 (이미 맞는 파일은 건너뜀)
  const r = await downloadAll('모드', tasks, onProgress);
  result.downloaded = r.downloaded;

  // 2) 지우기: 런처가 예전에 설치했는데 이제 manifest 에 없는 파일만
  for (const [rel, sha] of Object.entries(state.files)) {
    if (wanted.has(rel)) continue;
    if (!(rel.startsWith('mods/') || rel.startsWith('mods-disabled/') || rel.startsWith('resourcepacks/') || rel.startsWith('shaderpacks/'))) continue;
    const abs = path.join(gameDir, ...rel.split('/'));
    if (!(await exists(abs))) continue;
    // 플레이어가 같은 이름으로 다른 파일을 넣었으면 지우지 않음
    if ((await hashFile(abs, 'sha512')) !== sha) continue;
    await fs.rm(abs, { force: true });
    result.removed.push(rel);
  }

  // 3) 확인 안 된 모드 (플레이어가 직접 넣은 것) — 지우지 않고 알려만 줌
  const modsDir = path.join(gameDir, 'mods');
  for (const name of await fs.readdir(modsDir).catch(() => [] as string[])) {
    if (!name.endsWith('.jar')) continue;
    if (!wanted.has('mods/' + name)) result.unknownMods.push(name);
  }

  // 4) 상태 저장
  await writeState(gameDir, {
    packVersion: manifest.packVersion,
    files: Object.fromEntries([...wanted].map(([p, f]) => [p, f.hashes.sha512])),
    configsPlaced: [...configsPlaced].sort(),
  });
  return result;
}
