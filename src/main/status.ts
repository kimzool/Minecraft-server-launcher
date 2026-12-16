// 서버 상태 확인 — 마인크래프트 "서버 목록 핑"(Server List Ping) 방식
// 게임 안 멀티플레이 목록과 같은 방법이라 서버에 따로 설치할 것이 없습니다.
import dns from 'node:dns/promises';
import net from 'node:net';

export interface ServerStatus {
  online: boolean;
  players?: { online: number; max: number };
  version?: string;
  motd?: string;
  latencyMs?: number;
  error?: string;
}

function varInt(n: number): Buffer {
  const bytes: number[] = [];
  do { let b = n & 0x7f; n >>>= 7; if (n !== 0) b |= 0x80; bytes.push(b); } while (n !== 0);
  return Buffer.from(bytes);
}
function readVarInt(buf: Buffer, offset: number): [number, number] | null {
  let num = 0, shift = 0, pos = offset;
  while (true) {
    if (pos >= buf.length) return null;
    const b = buf[pos++];
    num |= (b & 0x7f) << shift;
    if (!(b & 0x80)) return [num, pos];
    shift += 7;
    if (shift > 35) throw new Error('VarInt 가 너무 길어요');
  }
}
const packet = (id: number, ...parts: Buffer[]) => { const body = Buffer.concat([varInt(id), ...parts]); return Buffer.concat([varInt(body.length), body]); };
const mcString = (s: string) => { const b = Buffer.from(s, 'utf8'); return Buffer.concat([varInt(b.length), b]); };

export function parseAddress(addr: string): { host: string; port: number | null } {
  const m = addr.trim().match(/^\[?([^\]]+?)\]?(?::(\d+))?$/);
  if (!m) throw new Error('서버 주소 형식이 이상해요');
  return { host: m[1], port: m[2] ? Number(m[2]) : null };
}

/** 포트가 없으면 _minecraft._tcp SRV 레코드 확인 (게임과 같은 동작) */
async function resolve(addr: string): Promise<{ host: string; port: number }> {
  const { host, port } = parseAddress(addr);
  if (port) return { host, port };
  try {
    const srv = await dns.resolveSrv(`_minecraft._tcp.${host}`);
    if (srv.length) return { host: srv[0].name, port: srv[0].port };
  } catch { /* SRV 없음 */ }
  return { host, port: 25565 };
}

function plainMotd(desc: any): string {
  if (typeof desc === 'string') return desc.replace(/§./g, '');
  if (!desc) return '';
  return ((desc.text ?? '') + (Array.isArray(desc.extra) ? desc.extra.map(plainMotd).join('') : '')).replace(/§./g, '');
}

export async function pingServer(address: string, timeoutMs = 5000): Promise<ServerStatus> {
  let target: { host: string; port: number };
  try { target = await resolve(address); } catch (e) { return { online: false, error: (e as Error).message }; }

  return new Promise(resolvePromise => {
    const sock = net.createConnection({ host: target.host, port: target.port });
    let buf = Buffer.alloc(0);
    let started = 0;
    let status: ServerStatus | null = null;
    const finish = (r: ServerStatus) => { sock.destroy(); clearTimeout(timer); resolvePromise(r); };
    const timer = setTimeout(() => finish(status ?? { online: false, error: '응답 시간 초과' }), timeoutMs);

    sock.on('connect', () => {
      const port = Buffer.alloc(2); port.writeUInt16BE(target.port);
      sock.write(packet(0x00, varInt(767 /* 1.21.1 */), mcString(target.host), port, varInt(1)));
      sock.write(packet(0x00));
    });
    sock.on('data', chunk => {
      buf = Buffer.concat([buf, chunk]);
      if (buf.length > 1 << 20) return finish({ online: false, error: '응답이 너무 커요' });
      try {
        const len = readVarInt(buf, 0); if (!len) return;
        const [plen, p0] = len; if (buf.length < p0 + plen) return;
        const pkt = buf.subarray(p0, p0 + plen); buf = buf.subarray(p0 + plen);
        const id = readVarInt(pkt, 0)!;
        if (!status && id[0] === 0x00) {
          const sl = readVarInt(pkt, id[1])!;
          const json = JSON.parse(pkt.subarray(sl[1], sl[1] + sl[0]).toString('utf8'));
          status = { online: true, players: { online: json.players?.online ?? 0, max: json.players?.max ?? 0 }, version: json.version?.name, motd: plainMotd(json.description) };
          const payload = Buffer.alloc(8); payload.writeBigInt64BE(BigInt(Date.now()));
          started = Date.now();
          sock.write(packet(0x01, payload));
        } else if (status && id[0] === 0x01) {
          finish({ ...status, latencyMs: Date.now() - started });
        }
      } catch (e) { finish(status ?? { online: false, error: '서버 응답을 읽지 못했어요' }); }
    });
    sock.on('error', e => finish(status ?? { online: false, error: (e as NodeJS.ErrnoException).code || e.message }));
    sock.on('close', () => finish(status ?? { online: false, error: '연결이 끊겼어요' }));
  });
}
