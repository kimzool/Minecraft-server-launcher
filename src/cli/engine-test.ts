// 설치 엔진 테스트용 명령줄 도구 (로그인·화면 없이 실행)
//
//   npm run engine:test -- --manifest .\docs\example\manifest.json --root .\test-root
//
// 옵션
//   --manifest <파일 또는 https 주소>   모드팩 manifest (필수)
//   --root <폴더>        설치 위치 (기본: %APPDATA%\Cobbleverse)
//   --groups a,b         켤 선택 모드 묶음 (기본: manifest 의 default 값)
//   --full-check         모든 파일 해시 전체 검사
//   --only <단계>        java | vanilla | fabric | modpack 중 하나만 실행
import { makePaths } from '../main/config';
import { Progress } from '../main/install/download';
import { installFabric } from '../main/install/fabric';
import { installAll } from '../main/install/index';
import { installJava } from '../main/install/java';
import { defaultEnabledGroups, loadManifest, syncModpack } from '../main/install/modpack';
import { installVanilla } from '../main/install/vanilla';
import { redact } from '../main/util/logsafe';

function arg(name: string): string | undefined {
  const i = process.argv.indexOf('--' + name);
  if (i < 0) return undefined;
  const v = process.argv[i + 1];
  return v && !v.startsWith('--') ? v : 'true';
}

const mb = (b: number) => (b / 1048576).toFixed(1) + 'MB';
let lastLine = '';
function show(p: Progress) {
  const line = `[${p.phase}] ${p.done}/${p.total} · ${mb(p.bytesDone)}/${mb(p.bytesTotal)}`;
  if (line === lastLine) return;
  lastLine = line;
  if (process.stdout.isTTY) process.stdout.write('\r' + line.padEnd(70));
  else if (p.done === p.total || p.done % 200 === 0) console.log(line);
}

async function main() {
  const manifestArg = arg('manifest');
  if (!manifestArg) { console.error('--manifest 가 필요해요.'); process.exit(1); }
  const paths = makePaths(arg('root') ? require('node:path').resolve(arg('root')!) : undefined);
  const manifest = await loadManifest(manifestArg);
  const groups = arg('groups') ? arg('groups')!.split(',').filter(Boolean) : defaultEnabledGroups(manifest);
  const only = arg('only');
  const fullCheck = arg('full-check') === 'true';
  console.log(`설치 위치: ${paths.root}\n팩 버전: ${manifest.packVersion} · MC ${manifest.minecraft} · Fabric ${manifest.loader.version}`);
  const t0 = Date.now();

  if (!only) {
    const r = await installAll(paths, { manifest, enabledGroups: groups, onProgress: show, fullCheck });
    console.log(`\n✔ 완료 (${((Date.now() - t0) / 1000).toFixed(1)}초)`);
    console.log(`  실행 버전: ${r.version.id} · mainClass ${r.version.mainClass} · 라이브러리 ${r.version.libraries.length}개`);
    console.log(`  Java: ${r.java.version} → ${r.java.java}`);
    console.log(`  모드팩: 새로 받음 ${r.modpack.downloaded} · 삭제 ${r.modpack.removed.length} · 켬 ${r.modpack.enabled.length} · 끔 ${r.modpack.disabled.length}`);
    if (r.modpack.removed.length) console.log('  삭제한 파일: ' + r.modpack.removed.join(', '));
    if (r.modpack.unknownMods.length) console.log('  ⚠ 확인 안 된 모드(직접 넣은 것): ' + r.modpack.unknownMods.join(', '));
    return;
  }
  switch (only) {
    case 'java': console.log(await installJava(paths, 'java-runtime-delta', show)); break;
    case 'vanilla': { const v = await installVanilla(paths, manifest.minecraft, show, !fullCheck); console.log(`\n${v.id} OK`); break; }
    case 'fabric': { const f = await installFabric(paths, manifest.minecraft, manifest.loader.version, show); console.log(`\n${f.id} OK`); break; }
    case 'modpack': console.log('\n', await syncModpack(paths.game, manifest, groups, show)); break;
    default: console.error('알 수 없는 --only 값'); process.exit(1);
  }
  console.log(`(${((Date.now() - t0) / 1000).toFixed(1)}초)`);
}

main().catch(e => { console.error('\n✖ ' + redact(e instanceof Error ? e.message : String(e))); process.exit(1); });
