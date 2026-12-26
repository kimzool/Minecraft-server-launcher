// 게임 안 [멀티플레이] 목록(servers.dat)에 김줄몬 서버를 넣어 둡니다.
// - 플레이어가 직접 추가한 서버는 그대로 두고, 김줄몬 서버만 맨 위에 하나 있게 맞춥니다.
// - servers.dat 은 압축하지 않은 NBT 파일입니다. 필요한 만큼만 읽고 쓰는 간단한 NBT 구현을 씁니다.
import fs from 'node:fs/promises';
import path from 'node:path';

// ── 최소 NBT ─────────────────────────────────────────────
type Tag =
  | { t: 1; v: number } | { t: 2; v: number } | { t: 3; v: number } | { t: 4; v: bigint }
  | { t: 5; v: number } | { t: 6; v: number } | { t: 7; v: Buffer } | { t: 8; v: string }
  | { t: 9; et: number; v: Tag[] } | { t: 10; v: Map<string, Tag> }
  | { t: 11; v: number[] } | { t: 12; v: bigint[] };

class Reader {
  o = 0;
  constructor(private b: Buffer) {}
  u8() { return this.b.readUInt8(this.o++); }
  i8() { return this.b.readInt8(this.o++); }
  i16() { const v = this.b.readInt16BE(this.o); this.o += 2; return v; }
  i32() { const v = this.b.readInt32BE(this.o); this.o += 4; return v; }
  i64() { const v = this.b.readBigInt64BE(this.o); this.o += 8; return v; }
  f32() { const v = this.b.readFloatBE(this.o); this.o += 4; return v; }
  f64() { const v = this.b.readDoubleBE(this.o); this.o += 8; return v; }
  str() { const n = this.b.readUInt16BE(this.o); this.o += 2; const s = this.b.toString('utf8', this.o, this.o + n); this.o += n; return s; }
  payload(t: number): Tag {
    switch (t) {
      case 1: return { t, v: this.i8() };
      case 2: return { t, v: this.i16() };
      case 3: return { t, v: this.i32() };
      case 4: return { t, v: this.i64() };
      case 5: return { t, v: this.f32() };
      case 6: return { t, v: this.f64() };
      case 7: { const n = this.i32(); const v = Buffer.from(this.b.subarray(this.o, this.o + n)); this.o += n; return { t, v }; }
      case 8: return { t, v: this.str() };
      case 9: { const et = this.u8(); const n = this.i32(); const v: Tag[] = []; for (let i = 0; i < n; i++) v.push(this.payload(et)); return { t, et, v }; }
      case 10: { const v = new Map<string, Tag>(); for (;;) { const ct = this.u8(); if (ct === 0) break; const name = this.str(); v.set(name, this.payload(ct)); } return { t, v }; }
      case 11: { const n = this.i32(); const v: number[] = []; for (let i = 0; i < n; i++) v.push(this.i32()); return { t, v }; }
      case 12: { const n = this.i32(); const v: bigint[] = []; for (let i = 0; i < n; i++) v.push(this.i64()); return { t, v }; }
      default: throw new Error(`알 수 없는 NBT 태그 ${t}`);
    }
  }
}

function writeTag(tag: Tag, out: Buffer[]) {
  const n = (size: number, fn: (b: Buffer) => void) => { const b = Buffer.alloc(size); fn(b); out.push(b); };
  const str = (s: string) => { const b = Buffer.from(s, 'utf8'); n(2, x => x.writeUInt16BE(b.length)); out.push(b); };
  switch (tag.t) {
    case 1: return n(1, b => b.writeInt8(tag.v));
    case 2: return n(2, b => b.writeInt16BE(tag.v));
    case 3: return n(4, b => b.writeInt32BE(tag.v));
    case 4: return n(8, b => b.writeBigInt64BE(tag.v));
    case 5: return n(4, b => b.writeFloatBE(tag.v));
    case 6: return n(8, b => b.writeDoubleBE(tag.v));
    case 7: n(4, b => b.writeInt32BE(tag.v.length)); out.push(tag.v); return;
    case 8: return str(tag.v);
    case 9: n(1, b => b.writeUInt8(tag.v.length ? tag.et : 0)); n(4, b => b.writeInt32BE(tag.v.length)); tag.v.forEach(x => writeTag(x, out)); return;
    case 10: for (const [k, v] of tag.v) { n(1, b => b.writeUInt8(v.t)); str(k); writeTag(v, out); } n(1, b => b.writeUInt8(0)); return;
    case 11: n(4, b => b.writeInt32BE(tag.v.length)); tag.v.forEach(x => n(4, b => b.writeInt32BE(x))); return;
    case 12: n(4, b => b.writeInt32BE(tag.v.length)); tag.v.forEach(x => n(8, b => b.writeBigInt64BE(x))); return;
  }
}

function readRoot(buf: Buffer): Map<string, Tag> {
  const r = new Reader(buf);
  if (r.u8() !== 10) throw new Error('servers.dat 형식이 아니에요');
  r.str();
  return (r.payload(10) as { t: 10; v: Map<string, Tag> }).v;
}
function writeRoot(root: Map<string, Tag>): Buffer {
  const out: Buffer[] = [Buffer.from([10, 0, 0])];
  writeTag({ t: 10, v: root }, out);
  return Buffer.concat(out);
}

// ── 서버 목록 ─────────────────────────────────────────────
const strOf = (c: Map<string, Tag>, k: string) => { const t = c.get(k); return t && t.t === 8 ? t.v : ''; };
const norm = (ip: string) => ip.trim().toLowerCase().replace(/:25565$/, '');

/**
 * 김줄몬 서버를 목록 맨 위에 둡니다. 이미 있으면(주소가 같으면) 맨 위로 옮기고 이름만 맞춥니다.
 * 플레이어가 추가한 다른 서버와 아이콘, 리소스팩 선택은 그대로 둡니다.
 */
export async function ensureServerListed(gameDir: string, name: string, address: string, legacy: string[] = []): Promise<'added' | 'moved' | 'kept'> {
  const file = path.join(gameDir, 'servers.dat');
  let root = new Map<string, Tag>();
  try { root = readRoot(await fs.readFile(file)); }
  catch (e) {
    // 파일이 없으면 새로 만듦. 망가진 파일은 백업해 두고 새로 만듦
    if ((e as NodeJS.ErrnoException).code !== 'ENOENT') await fs.copyFile(file, file + '.broken').catch(() => {});
  }
  const list = root.get('servers');
  const servers: Map<string, Tag>[] = list && list.t === 9 && list.et === 10 ? list.v.map(x => (x as { t: 10; v: Map<string, Tag> }).v) : [];

  // 같은 주소가 여러 개면(예: 빠른 접속이 만든 숨김 항목) 하나로 합침
  const isOurs = (s: Map<string, Tag>) => norm(strOf(s, 'ip')) === norm(address);
  const isHidden = (s: Map<string, Tag>) => { const h = s.get('hidden'); return !!h && h.t === 1 && h.v !== 0; };
  // [변경] 예전 주소로 런처가 넣었던 항목(이름이 김줄몬이거나 빠른 접속이 만든 숨김 항목)은 새 주소로 옮김
  // 플레이어가 다른 이름으로 직접 추가한 예전 주소(예: 테스트 서버)는 그대로 둠
  const legacySet = new Set(legacy.map(norm).filter(a => a && a !== norm(address)));
  for (const s of servers) {
    if (legacySet.has(norm(strOf(s, 'ip'))) && (strOf(s, 'name') === name || isHidden(s))) s.set('ip', { t: 8, v: address });
  }
  const ours = servers.filter(isOurs);
  let result: 'added' | 'moved' | 'kept';
  if (ours.length === 1 && servers[0] === ours[0] && strOf(ours[0], 'name') === name && !isHidden(ours[0])) result = 'kept';
  else if (ours.length) {
    // 보이는 항목(아이콘 등 보존)을 우선, 없으면 첫 항목을 씀
    const s = ours.find(x => !isHidden(x)) ?? ours[0];
    for (let i = servers.length - 1; i >= 0; i--) if (isOurs(servers[i])) servers.splice(i, 1);
    s.set('name', { t: 8, v: name });
    // 게임이 [여행 떠나기]의 빠른 접속으로 만든 항목은 "숨김"으로 저장돼서 목록에 안 보임 → 보이게 바꿈
    s.set('hidden', { t: 1, v: 0 });
    servers.unshift(s);
    result = 'moved';
  } else {
    servers.unshift(new Map<string, Tag>([['name', { t: 8, v: name }], ['ip', { t: 8, v: address }], ['hidden', { t: 1, v: 0 }]]));
    result = 'added';
  }
  if (result === 'kept') return result;

  root.set('servers', { t: 9, et: 10, v: servers.map(v => ({ t: 10 as const, v })) });
  await fs.mkdir(gameDir, { recursive: true });
  const tmp = file + '.tmp';
  await fs.writeFile(tmp, writeRoot(root));
  await fs.rename(tmp, file);
  return result;
}
