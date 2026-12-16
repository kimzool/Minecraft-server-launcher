// Java 21 런타임 자동 설치 — Mojang 공식 런타임(공식 런처가 쓰는 것)을 런처 전용 폴더에 받습니다.
// 플레이어가 Java 를 따로 설치할 필요가 없습니다.
import fs from 'node:fs/promises';
import path from 'node:path';
import { Paths } from '../config';
import { downloadAll, fetchJson, FileTask, ProgressFn } from './download';

const RUNTIME_INDEX = 'https://launchermeta.mojang.com/v1/products/java-runtime/2ec0cc96c44e5a76b9c8b7c39df7210883d12871/all.json';

function platformKey(): string {
  const a = process.arch;
  if (process.platform === 'win32') return a === 'arm64' ? 'windows-arm64' : a === 'ia32' ? 'windows-x86' : 'windows-x64';
  if (process.platform === 'darwin') return a === 'arm64' ? 'mac-os-arm64' : 'mac-os';
  return a === 'ia32' ? 'linux-i386' : 'linux';
}

interface RuntimeFile {
  type: 'file' | 'directory' | 'link';
  executable?: boolean;
  target?: string;
  downloads?: { raw: { sha1: string; size: number; url: string } };
}

export interface JavaInfo { home: string; javaw: string; java: string; version: string }

/** component 예: java-runtime-delta (MC 1.21.1 → Java 21) */
export async function installJava(paths: Paths, component: string, onProgress?: ProgressFn): Promise<JavaInfo> {
  const key = platformKey();
  const home = path.join(paths.runtime, component, key);
  const marker = path.join(home, '.cbv-runtime.json');

  let manifestRef: { sha1: string; size: number; url: string } | undefined;
  let version = '';
  try {
    const index = await fetchJson<Record<string, Record<string, any[]>>>(RUNTIME_INDEX);
    const entry = index[key]?.[component]?.[0];
    if (!entry) throw new Error(`이 컴퓨터(${key})용 Java 런타임(${component})이 Mojang 목록에 없어요.`);
    manifestRef = entry.manifest; version = entry.version.name;
  } catch (e) {
    // 오프라인: 이미 설치돼 있으면 그대로 사용
    const prev = await fs.readFile(marker, 'utf8').then(JSON.parse).catch(() => null);
    if (prev) return describe(home, prev.version);
    throw e;
  }

  const manifest = await fetchJson<{ files: Record<string, RuntimeFile> }>(manifestRef!.url, {
    dest: path.join(paths.runtime, component, `${key}.manifest.json`), sha1: manifestRef!.sha1, size: manifestRef!.size,
  });

  const tasks: FileTask[] = [];
  const links: [string, string][] = [];
  for (const [rel, f] of Object.entries(manifest.files)) {
    const dest = path.join(home, ...rel.split('/'));
    if (!dest.startsWith(home + path.sep)) throw new Error(`런타임 목록에 잘못된 경로가 있어요: ${rel}`); // 경로 탈출 방지
    if (f.type === 'directory') await fs.mkdir(dest, { recursive: true });
    else if (f.type === 'file' && f.downloads) tasks.push({ urls: [f.downloads.raw.url], dest, sha1: f.downloads.raw.sha1, size: f.downloads.raw.size, executable: f.executable });
    else if (f.type === 'link' && f.target) links.push([dest, f.target]);
  }
  await downloadAll('Java 21', tasks, onProgress);

  if (process.platform !== 'win32') {
    for (const [dest, target] of links) {
      const resolved = path.resolve(path.dirname(dest), target);
      if (!resolved.startsWith(home + path.sep)) continue;
      await fs.rm(dest, { force: true });
      await fs.mkdir(path.dirname(dest), { recursive: true });
      await fs.symlink(target, dest).catch(() => {});
    }
  }
  await fs.writeFile(marker, JSON.stringify({ component, platform: key, version }));
  return describe(home, version);
}

function describe(home: string, version: string): JavaInfo {
  const bin = process.platform === 'darwin' ? path.join(home, 'jre.bundle', 'Contents', 'Home', 'bin') : path.join(home, 'bin');
  return {
    home, version,
    java: path.join(bin, process.platform === 'win32' ? 'java.exe' : 'java'),
    javaw: path.join(bin, process.platform === 'win32' ? 'javaw.exe' : 'java'),
  };
}
