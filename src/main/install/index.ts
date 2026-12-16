// 설치 엔진 전체 흐름: Java → 마인크래프트 본체 → Fabric → 모드팩
import { Paths } from '../config';
import { ProgressFn } from './download';
import { installFabric, mergeVersions } from './fabric';
import { installJava, JavaInfo } from './java';
import { Manifest, syncModpack, SyncResult } from './modpack';
import { installVanilla, VersionJson } from './vanilla';

export interface InstallOptions {
  manifest: Manifest;
  enabledGroups: string[];
  onProgress?: ProgressFn;
  /** true: 모든 파일 해시 전체 검사 (문제 해결 → 게임 파일 검사·복구) */
  fullCheck?: boolean;
}

export interface InstallResult {
  version: VersionJson;   // 바닐라 + Fabric 합친 실행 정보
  java: JavaInfo;
  modpack: SyncResult;
}

export async function installAll(paths: Paths, opts: InstallOptions): Promise<InstallResult> {
  const m = opts.manifest;
  const quick = !opts.fullCheck;
  const vanilla = await installVanilla(paths, m.minecraft, opts.onProgress, quick);
  const component = vanilla.javaVersion?.component ?? 'java-runtime-delta';
  if (vanilla.javaVersion && vanilla.javaVersion.majorVersion !== m.java.major)
    throw new Error(`manifest 의 Java ${m.java.major} 와 Mojang 이 요구하는 Java ${vanilla.javaVersion.majorVersion} 이(가) 달라요.`);
  const java = await installJava(paths, component, opts.onProgress);
  const fabric = await installFabric(paths, m.minecraft, m.loader.version, opts.onProgress);
  const modpack = await syncModpack(paths.game, m, opts.enabledGroups, opts.onProgress);
  return { version: mergeVersions(vanilla, fabric), java, modpack };
}
