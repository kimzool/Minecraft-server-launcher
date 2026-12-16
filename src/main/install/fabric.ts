// Fabric 로더 설치 — 지정한 버전으로 고정합니다. (Fabric 공식 meta / maven 에서 받음)
import fs from 'node:fs/promises';
import path from 'node:path';
import { Paths } from '../config';
import { downloadAll, fetchJson, ProgressFn } from './download';
import { libraryTasks, VersionJson } from './vanilla';

const FABRIC_META = 'https://meta.fabricmc.net/v2';

export function fabricVersionId(mc: string, loader: string) { return `fabric-loader-${loader}-${mc}`; }

export async function installFabric(paths: Paths, mc: string, loader: string, onProgress?: ProgressFn): Promise<VersionJson> {
  const id = fabricVersionId(mc, loader);
  const dest = path.join(paths.versions, id, `${id}.json`);
  let profile: VersionJson;
  try {
    profile = await fetchJson<VersionJson>(`${FABRIC_META}/versions/loader/${encodeURIComponent(mc)}/${encodeURIComponent(loader)}/profile/json`);
    if (profile.id !== id) throw new Error(`Fabric 프로필 id 가 예상과 달라요: ${profile.id}`);
    await fs.mkdir(path.dirname(dest), { recursive: true });
    await fs.writeFile(dest, JSON.stringify(profile, null, 2));
  } catch (e) {
    // 오프라인이면 저장해 둔 프로필 사용
    try { profile = JSON.parse(await fs.readFile(dest, 'utf8')); }
    catch { throw new Error(`Fabric ${loader} 정보를 받지 못했어요: ${(e as Error).message}`); }
  }
  await downloadAll('Fabric', libraryTasks(paths, profile.libraries), onProgress);
  return profile;
}

/** 바닐라 + Fabric 프로필 합치기 (Fabric 라이브러리가 같은 이름의 바닐라 라이브러리를 대체) */
export function mergeVersions(vanilla: VersionJson, fabric: VersionJson): VersionJson {
  const key = (n: string) => n.split(':').slice(0, 2).join(':') + (n.split(':')[3] ? ':' + n.split(':')[3] : '');
  const fabricKeys = new Set(fabric.libraries.map(l => key(l.name)));
  return {
    ...vanilla,
    id: fabric.id,
    mainClass: fabric.mainClass,
    libraries: [...fabric.libraries, ...vanilla.libraries.filter(l => !fabricKeys.has(key(l.name)))],
    arguments: {
      game: [...(vanilla.arguments?.game ?? []), ...(fabric.arguments?.game ?? [])],
      jvm: [...(vanilla.arguments?.jvm ?? []), ...(fabric.arguments?.jvm ?? [])],
    },
  };
}
