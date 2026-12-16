#!/usr/bin/env node
// ═══════════════════════════════════════════════════════════════
// 코블버스 런처 — 모드팩 manifest 생성기 (관리자용)
//
// 사용법 (명령어 한 줄):
//   node tools/make-manifest.mjs --src ./pack --out ./dist --version 2026.12.16-1 --loader 0.17.2 \
//        --base-url https://example.com/pack/
//
// --src 폴더 구조:
//   pack/
//     mods/                     필수 모드 (.jar)
//     mods-optional/<id>/       선택 모드 묶음. 폴더 이름이 묶음 id 가 됩니다. (예: minimap, performance)
//       _info.json              (선택) {"name":"미니맵","description":"...","default":false}
//     config/                   기본 설정. 처음 설치할 때만 넣고, 그 뒤에는 플레이어 설정을 덮어쓰지 않습니다.
//     config-force/             항상 서버 값으로 맞출 설정 (꼭 필요한 것만). 실제 경로는 config/ 로 들어갑니다.
//     resourcepacks/            서버 리소스팩 (런처가 관리하는 파일만 건드립니다)
//
// 동작:
//   1) 모든 파일의 크기, SHA-1, SHA-512 를 계산합니다.
//   2) .jar 파일은 Modrinth API(해시 조회)로 공식 다운로드 주소를 찾습니다.
//      → 찾으면 Modrinth CDN 주소를 그대로 씁니다. (우리 서버에 올리지 않음)
//   3) Modrinth 에 없는 파일은 "직접 호스팅" 으로 표시하고 --base-url 아래 주소를 씁니다.
//      재배포 허락을 확인하기 전에는 배포하지 마세요. 확인 안 된 파일이 있으면 경고하고 종료 코드 2 로 끝납니다.
//   4) dist/manifest.json, dist/licenses.md(라이선스 표), dist/upload/(직접 호스팅할 파일만) 를 만듭니다.
//
// 외부 라이브러리 없음. Node.js 20 이상 필요 (내장 fetch 사용).
// ═══════════════════════════════════════════════════════════════

import { createHash } from 'node:crypto';
import { createReadStream } from 'node:fs';
import fs from 'node:fs/promises';
import path from 'node:path';

const MODRINTH = 'https://api.modrinth.com/v2';
const UA = 'cobbleverse-launcher-manifest-tool/1.0';

// ── 인자 읽기 ──────────────────────────────────────────────
function parseArgs(argv) {
  const out = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) continue;
    const key = a.slice(2);
    const next = argv[i + 1];
    if (next === undefined || next.startsWith('--')) out[key] = true;
    else { out[key] = next; i++; }
  }
  return out;
}

const args = parseArgs(process.argv.slice(2));
if (args.help || !args.src) {
  console.log(`사용법: node tools/make-manifest.mjs --src <팩 폴더> [--out dist] [--version 2026.12.16-1]
       [--minecraft 1.21.1] [--loader 0.17.2] [--java 21] [--base-url https://.../pack/]
       [--server-name 코블버스] [--server-address play.example.com:25565]
       [--allow <파일이름,...>]   재배포 허락을 확인한 직접 호스팅 파일 (쉼표로 구분)
       [--offline]               Modrinth 조회를 건너뜀 (테스트용)`);
  process.exit(args.help ? 0 : 1);
}

const SRC = path.resolve(args.src);
const OUT = path.resolve(args.out || 'dist');
const BASE_URL = args['base-url'] ? String(args['base-url']).replace(/\/?$/, '/') : null;
const ALLOW = new Set(String(args.allow || '').split(',').map(s => s.trim()).filter(Boolean));

// ── 도우미 ────────────────────────────────────────────────
async function exists(p) { try { await fs.access(p); return true; } catch { return false; } }

async function walk(dir) {
  if (!(await exists(dir))) return [];
  const res = [];
  for (const ent of await fs.readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, ent.name);
    if (ent.isDirectory()) res.push(...await walk(full));
    else if (ent.isFile() && ent.name !== '_info.json' && !ent.name.startsWith('.')) res.push(full);
  }
  return res.sort();
}

function hashFile(file) {
  return new Promise((resolve, reject) => {
    const s1 = createHash('sha1'), s512 = createHash('sha512');
    let size = 0;
    createReadStream(file)
      .on('data', b => { s1.update(b); s512.update(b); size += b.length; })
      .on('error', reject)
      .on('end', () => resolve({ size, sha1: s1.digest('hex'), sha512: s512.digest('hex') }));
  });
}

const posix = p => p.split(path.sep).join('/');

async function fetchJson(url, init = {}) {
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const r = await fetch(url, { ...init, headers: { 'User-Agent': UA, 'Content-Type': 'application/json', ...(init.headers || {}) } });
      if (r.status === 429) { await new Promise(r2 => setTimeout(r2, 2000 * attempt)); continue; }
      if (!r.ok) throw new Error(`HTTP ${r.status} ${url}`);
      return await r.json();
    } catch (e) {
      if (attempt === 3) throw e;
      await new Promise(r2 => setTimeout(r2, 1000 * attempt));
    }
  }
}

// ── 1. 파일 모으기 ─────────────────────────────────────────
const entries = []; // { abs, path(설치 경로), kind, group }

for (const f of await walk(path.join(SRC, 'mods')))
  entries.push({ abs: f, path: 'mods/' + posix(path.relative(path.join(SRC, 'mods'), f)), kind: 'mod', group: null });

const optionalGroups = [];
const optDir = path.join(SRC, 'mods-optional');
if (await exists(optDir)) {
  for (const ent of (await fs.readdir(optDir, { withFileTypes: true })).filter(e => e.isDirectory()).sort((a, b) => a.name.localeCompare(b.name))) {
    const gdir = path.join(optDir, ent.name);
    let info = {};
    if (await exists(path.join(gdir, '_info.json'))) info = JSON.parse(await fs.readFile(path.join(gdir, '_info.json'), 'utf8'));
    optionalGroups.push({ id: ent.name, name: info.name || ent.name, description: info.description || '', default: !!info.default });
    for (const f of await walk(gdir))
      entries.push({ abs: f, path: 'mods/' + posix(path.relative(gdir, f)), kind: 'mod', group: ent.name });
  }
}

for (const f of await walk(path.join(SRC, 'config')))
  entries.push({ abs: f, path: 'config/' + posix(path.relative(path.join(SRC, 'config'), f)), kind: 'config', group: null, policy: 'once' });
for (const f of await walk(path.join(SRC, 'config-force')))
  entries.push({ abs: f, path: 'config/' + posix(path.relative(path.join(SRC, 'config-force'), f)), kind: 'config', group: null, policy: 'always' });
for (const f of await walk(path.join(SRC, 'resourcepacks')))
  entries.push({ abs: f, path: 'resourcepacks/' + posix(path.relative(path.join(SRC, 'resourcepacks'), f)), kind: 'resourcepack', group: null });

if (entries.length === 0) { console.error(`✖ ${SRC} 안에서 파일을 찾지 못했어요. mods/ 폴더가 있는지 확인해 주세요.`); process.exit(1); }

// 같은 설치 경로가 두 번 나오면 안 됩니다.
const seen = new Map();
for (const e of entries) {
  if (seen.has(e.path)) { console.error(`✖ 설치 경로가 겹쳐요: ${e.path}\n   ${seen.get(e.path)}\n   ${e.abs}`); process.exit(1); }
  seen.set(e.path, e.abs);
}

console.log(`파일 ${entries.length}개 해시 계산 중...`);
for (const e of entries) Object.assign(e, await hashFile(e.abs));

// ── 2. Modrinth 해시 조회 ───────────────────────────────────
const jars = entries.filter(e => e.abs.endsWith('.jar'));
let versionsByHash = {};
let projects = {};
if (!args.offline && jars.length) {
  console.log(`Modrinth 에서 모드 ${jars.length}개 조회 중...`);
  versionsByHash = await fetchJson(`${MODRINTH}/version_files`, {
    method: 'POST', body: JSON.stringify({ hashes: jars.map(j => j.sha512), algorithm: 'sha512' }),
  });
  const ids = [...new Set(Object.values(versionsByHash).map(v => v.project_id))];
  if (ids.length) {
    const list = await fetchJson(`${MODRINTH}/projects?ids=${encodeURIComponent(JSON.stringify(ids))}`);
    for (const p of list) projects[p.id] = p;
  }
}

// ── 3. manifest 항목 만들기 ─────────────────────────────────
const files = [];
const licenseRows = [];
const blocked = [];
const upload = [];

for (const e of entries) {
  const item = {
    path: e.path,
    size: e.size,
    hashes: { sha1: e.sha1, sha512: e.sha512 },
    type: e.kind,                         // mod | config | resourcepack
    required: e.group === null,
    ...(e.group ? { optionalGroup: e.group } : {}),
    ...(e.policy ? { policy: e.policy } : {}), // config: once(처음만) | always(항상 서버 값)
  };

  const v = versionsByHash[e.sha512];
  if (v) {
    const vf = v.files.find(f => f.hashes.sha512 === e.sha512);
    const p = projects[v.project_id] || {};
    item.source = { type: 'modrinth', projectId: v.project_id, versionId: v.id };
    item.downloads = [vf.url];
    licenseRows.push({
      file: path.basename(e.path), name: p.title || v.name, version: v.version_number,
      license: p.license?.id || '?', source: `[Modrinth](https://modrinth.com/project/${p.slug || v.project_id})`,
      redistribute: '필요 없음 (Modrinth 공식 주소에서 받음)',
    });
  } else {
    const fname = path.basename(e.path);
    item.source = { type: 'self-hosted' };
    item.downloads = BASE_URL ? [BASE_URL + e.path.split('/').map(encodeURIComponent).join('/')] : [];
    const isOwnData = e.kind !== 'mod';
    const ok = isOwnData || ALLOW.has(fname);
    upload.push(e);
    if (!ok) blocked.push(fname);
    if (e.kind === 'mod') licenseRows.push({
      file: fname, name: fname, version: '-', license: '직접 확인 필요', source: '직접 호스팅',
      redistribute: ALLOW.has(fname) ? '허락 확인됨 (--allow)' : '⚠ 확인 안 됨: CurseForge 등 공식 주소를 쓰거나 제작자 허락을 받아야 함',
    });
  }
  files.push(item);
}

// ── 4. 결과 쓰기 ──────────────────────────────────────────
const manifest = {
  schema: 1,
  packVersion: String(args.version || new Date().toISOString().slice(0, 10)),
  generatedAt: new Date().toISOString(),
  minecraft: String(args.minecraft || '1.21.1'),
  loader: { type: 'fabric', version: String(args.loader || '0.17.2') },
  java: { major: Number(args.java || 21) },
  server: {
    name: String(args['server-name'] || '김줄몬'),
    address: args['server-address'] ? String(args['server-address']) : null,
  },
  optionalGroups,
  files,
};

await fs.mkdir(OUT, { recursive: true });
await fs.writeFile(path.join(OUT, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n');

const md = ['# 모드 라이선스·재배포 확인표', '', `팩 버전: ${manifest.packVersion}`, '',
  '| 파일 | 모드 | 버전 | 라이선스 | 받는 곳 | 우리 서버에 올려도 되나 |', '|---|---|---|---|---|---|',
  ...licenseRows.map(r => `| ${r.file} | ${r.name} | ${r.version} | ${r.license} | ${r.source} | ${r.redistribute} |`), ''];
await fs.writeFile(path.join(OUT, 'licenses.md'), md.join('\n'));

const upDir = path.join(OUT, 'upload');
await fs.rm(upDir, { recursive: true, force: true });
for (const e of upload) {
  if (blocked.includes(path.basename(e.path))) continue; // 확인 안 된 모드는 복사도 하지 않음
  const dest = path.join(upDir, ...e.path.split('/'));
  await fs.mkdir(path.dirname(dest), { recursive: true });
  await fs.copyFile(e.abs, dest);
}

const mr = files.filter(f => f.source.type === 'modrinth').length;
console.log(`✔ manifest.json 작성 완료: 파일 ${files.length}개 (Modrinth ${mr}개, 직접 호스팅 ${files.length - mr}개)`);
console.log(`  ${path.join(OUT, 'manifest.json')}`);
console.log(`  ${path.join(OUT, 'licenses.md')}`);
if (upload.length) console.log(`  직접 올릴 파일: ${path.join(OUT, 'upload')} (manifest.json 과 같은 곳에 올려 주세요)`);
if (upload.length && !BASE_URL) console.log('  ⚠ --base-url 이 없어서 직접 호스팅 파일의 다운로드 주소가 비어 있어요.');
if (blocked.length) {
  console.error(`\n⚠ Modrinth 에서 찾지 못한 모드 ${blocked.length}개는 재배포 허락을 확인해야 해요:`);
  for (const b of blocked) console.error(`   - ${b}`);
  console.error('  허락을 확인했다면 --allow "파일이름.jar" 로 다시 실행하세요. 그 전에는 배포하지 마세요.');
  process.exit(2);
}
