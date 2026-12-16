// 마인크래프트 본체·라이브러리·에셋 설치 — 모두 Mojang 공식 서버에서 받습니다.
// (우리가 본체 파일을 직접 배포하지 않음)
import fs from 'node:fs/promises';
import path from 'node:path';
import { Paths } from '../config';
import { downloadAll, fetchJson, FileTask, ProgressFn } from './download';
import { mavenPath, rulesAllow, Rule } from './rules';

const VERSION_MANIFEST = 'https://piston-meta.mojang.com/mc/game/version_manifest_v2.json';
const ASSET_BASE = 'https://resources.download.minecraft.net/';

export interface Artifact { path?: string; sha1: string; size: number; url: string }
export interface Library {
  name: string;
  downloads?: { artifact?: Artifact; classifiers?: Record<string, Artifact> };
  natives?: Record<string, string>;
  rules?: Rule[];
  url?: string; sha1?: string; size?: number; sha512?: string; // Fabric 형식
}
export interface VersionJson {
  id: string;
  inheritsFrom?: string;
  mainClass: string;
  type?: string;
  assets?: string;
  assetIndex?: { id: string; sha1: string; size: number; totalSize: number; url: string };
  downloads?: { client: Artifact };
  libraries: Library[];
  arguments?: { game: any[]; jvm: any[] };
  javaVersion?: { component: string; majorVersion: number };
  logging?: { client?: { argument: string; file: { id: string; sha1: string; size: number; url: string } } };
}

export async function getVersionJson(paths: Paths, mcVersion: string): Promise<VersionJson> {
  const dest = path.join(paths.versions, mcVersion, `${mcVersion}.json`);
  const list = await fetchJson<{ versions: { id: string; url: string; sha1: string }[] }>(VERSION_MANIFEST)
    .catch(() => null); // 오프라인이면 캐시 사용
  if (!list) return JSON.parse(await fs.readFile(dest, 'utf8'));
  const entry = list.versions.find(v => v.id === mcVersion);
  if (!entry) throw new Error(`Mojang 버전 목록에 ${mcVersion} 이(가) 없어요.`);
  return fetchJson<VersionJson>(entry.url, { dest, sha1: entry.sha1 });
}

/** 이 운영체제에서 필요한 라이브러리 다운로드 목록 */
export function libraryTasks(paths: Paths, libs: Library[]): FileTask[] {
  const tasks: FileTask[] = [];
  for (const lib of libs) {
    if (!rulesAllow(lib.rules)) continue;
    const a = lib.downloads?.artifact;
    if (a) {
      const p = a.path || mavenPath(lib.name);
      tasks.push({ urls: [a.url], dest: path.join(paths.libraries, p), sha1: a.sha1, size: a.size });
    } else if (lib.url) {
      // Fabric 형식: maven 저장소 주소 + 이름
      const p = mavenPath(lib.name);
      tasks.push({ urls: [lib.url.replace(/\/?$/, '/') + p], dest: path.join(paths.libraries, p), sha1: lib.sha1, sha512: lib.sha512, size: lib.size });
    }
    // 예전 형식의 natives 분류자 (1.21.1 에서는 거의 쓰이지 않지만 호환용)
    if (lib.natives && lib.downloads?.classifiers) {
      const key = lib.natives[process.platform === 'win32' ? 'windows' : process.platform === 'darwin' ? 'osx' : 'linux'];
      const c = key && lib.downloads.classifiers[key.replace('${arch}', process.arch === 'x64' ? '64' : '32')];
      if (c) tasks.push({ urls: [c.url], dest: path.join(paths.libraries, c.path || mavenPath(lib.name + ':' + key)), sha1: c.sha1, size: c.size });
    }
  }
  return tasks;
}

export async function installVanilla(paths: Paths, mcVersion: string, onProgress?: ProgressFn, quick = true): Promise<VersionJson> {
  const v = await getVersionJson(paths, mcVersion);

  // 1) 본체 jar + 로그 설정 + 라이브러리
  const tasks: FileTask[] = [];
  if (!v.downloads?.client) throw new Error('버전 정보에 클라이언트 파일이 없어요.');
  tasks.push({ urls: [v.downloads.client.url], dest: path.join(paths.versions, v.id, `${v.id}.jar`), sha1: v.downloads.client.sha1, size: v.downloads.client.size });
  if (v.logging?.client) {
    const f = v.logging.client.file;
    tasks.push({ urls: [f.url], dest: path.join(paths.assets, 'log_configs', f.id), sha1: f.sha1, size: f.size });
  }
  tasks.push(...libraryTasks(paths, v.libraries));
  await downloadAll('게임 파일', tasks, onProgress, { quick });

  // 2) 에셋 (소리·언어·텍스처)
  if (!v.assetIndex) throw new Error('버전 정보에 에셋 목록이 없어요.');
  const idx = await fetchJson<{ objects: Record<string, { hash: string; size: number }> }>(v.assetIndex.url, {
    dest: path.join(paths.assets, 'indexes', `${v.assetIndex.id}.json`), sha1: v.assetIndex.sha1, size: v.assetIndex.size,
  });
  const assetTasks: FileTask[] = Object.values(idx.objects).map(o => ({
    urls: [`${ASSET_BASE}${o.hash.slice(0, 2)}/${o.hash}`],
    dest: path.join(paths.assets, 'objects', o.hash.slice(0, 2), o.hash),
    sha1: o.hash, size: o.size,
  }));
  await downloadAll('에셋', assetTasks, onProgress, { concurrency: 16, quick });
  return v;
}
