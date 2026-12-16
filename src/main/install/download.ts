// 다운로드 엔진
// - HTTPS 주소만 허용
// - 임시 파일(.part)로 받고, 끊기면 HTTP Range 로 이어받기
// - 실패하면 지수 대기 후 재시도, 그래도 안 되면 다음 주소(미러)로
// - 크기·해시(SHA-1 / SHA-512)가 맞을 때만 최종 파일로 이름을 바꿈
// - 이미 있는 파일은 해시가 맞으면 건너뜀
import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream } from 'node:fs';
import fs from 'node:fs/promises';
import path from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';

export interface FileTask {
  urls: string[];
  dest: string;
  size?: number;
  sha1?: string;
  sha512?: string;
  /** 실행 권한 (macOS/Linux Java 런타임용) */
  executable?: boolean;
}

export interface Progress {
  phase: string;
  done: number;
  total: number;
  bytesDone: number;
  bytesTotal: number;
  current?: string;
}
export type ProgressFn = (p: Progress) => void;

export class DownloadError extends Error {
  constructor(message: string, public readonly task?: FileTask) { super(message); }
}

const USER_AGENT = 'KimzoolmonLauncher/0.1';

/** 화면의 [취소] 버튼용: 진행 중인 모든 다운로드를 멈춤 */
let globalSignal: AbortSignal | undefined;
export function setAbortSignal(s: AbortSignal | undefined) { globalSignal = s; }
const MAX_ATTEMPTS = 4;

export async function hashFile(file: string, algo: 'sha1' | 'sha512'): Promise<string> {
  const h = createHash(algo);
  await pipeline(createReadStream(file), h);
  return h.digest('hex');
}

async function statSize(file: string): Promise<number | null> {
  try { return (await fs.stat(file)).size; } catch { return null; }
}

/** 파일이 이미 올바른지 확인 (크기 → 해시 순서로 빠르게) */
export async function isValid(task: FileTask, quick = false): Promise<boolean> {
  const size = await statSize(task.dest);
  if (size === null) return false;
  if (task.size !== undefined && size !== task.size) return false;
  // 빠른 확인: 크기만 비교 (평소 실행용). 전체 해시 검사는 [문제 해결 → 게임 파일 검사]에서
  if (quick && task.size !== undefined) return true;
  if (task.sha512) return (await hashFile(task.dest, 'sha512')) === task.sha512.toLowerCase();
  if (task.sha1) return (await hashFile(task.dest, 'sha1')) === task.sha1.toLowerCase();
  // 해시가 없는 파일은 크기만으로 판단 (Mojang/Fabric/Modrinth 파일은 모두 해시가 있음)
  return task.size !== undefined;
}

const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));

async function downloadOnce(url: string, task: FileTask, onBytes: (n: number) => void, signal?: AbortSignal): Promise<void> {
  if (!url.startsWith('https://')) throw new DownloadError(`HTTPS 가 아닌 주소는 받지 않아요: ${url}`, task);
  const part = task.dest + '.part';
  await fs.mkdir(path.dirname(task.dest), { recursive: true });

  let start = (await statSize(part)) ?? 0;
  if (task.size !== undefined && start > task.size) { await fs.rm(part, { force: true }); start = 0; }

  const headers: Record<string, string> = { 'User-Agent': USER_AGENT };
  if (start > 0) headers.Range = `bytes=${start}-`;
  const res = await fetch(url, { headers, signal, redirect: 'follow' });
  if (res.url && !res.url.startsWith('https://')) throw new DownloadError('HTTPS 가 아닌 주소로 이동돼서 중단했어요.', task);

  let append = false;
  if (res.status === 206) append = true;
  else if (res.status === 200) start = 0; // 서버가 이어받기를 지원하지 않으면 처음부터
  else if (res.status === 416) { await fs.rm(part, { force: true }); throw new DownloadError(`HTTP 416 (이어받기 범위 오류)`, task); }
  else throw new DownloadError(`HTTP ${res.status}`, task);
  if (!res.body) throw new DownloadError('응답 본문이 비어 있어요.', task);

  if (append) onBytes(start);
  const out = createWriteStream(part, { flags: append ? 'a' : 'w' });
  const body = Readable.fromWeb(res.body as any);
  body.on('data', (c: Buffer) => onBytes(c.length));
  await pipeline(body, out);

  // 검증
  const size = (await statSize(part)) ?? -1;
  if (task.size !== undefined && size !== task.size) {
    if (size > task.size) await fs.rm(part, { force: true });
    throw new DownloadError(`크기가 달라요 (받은 ${size} / 예상 ${task.size})`, task);
  }
  if (task.sha512 || task.sha1) {
    const algo = task.sha512 ? 'sha512' : 'sha1';
    const want = (task.sha512 || task.sha1)!.toLowerCase();
    const got = await hashFile(part, algo);
    if (got !== want) {
      await fs.rm(part, { force: true }); // 깨진 파일은 이어받지 말고 지움
      throw new DownloadError(`해시가 맞지 않아요 (${algo})`, task);
    }
  }
  await fs.rm(task.dest, { force: true });
  await fs.rename(part, task.dest);
  if (task.executable && process.platform !== 'win32') await fs.chmod(task.dest, 0o755);
}

/** 파일 하나 받기: 재시도 + 미러 전환 + 이어받기 */
export async function downloadFile(task: FileTask, onBytes: (n: number) => void = () => {}, signal?: AbortSignal, quick = false): Promise<'skipped' | 'downloaded'> {
  if (await isValid(task, quick)) {
    if (task.executable && process.platform !== 'win32') await fs.chmod(task.dest, 0o755);
    return 'skipped';
  }
  if (!task.urls.length) throw new DownloadError(`다운로드 주소가 없어요: ${path.basename(task.dest)}`, task);
  let lastErr: unknown;
  for (const url of task.urls) {
    for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
      let counted = 0;
      try {
        await downloadOnce(url, task, n => { counted += n; onBytes(n); }, signal);
        return 'downloaded';
      } catch (e) {
        if (signal?.aborted) throw e;
        onBytes(-counted); // 실패한 시도의 진행량은 되돌림 (이어받기 시 다시 더해짐)
        lastErr = e;
        if (e instanceof DownloadError && /HTTP 4(0[0-9]|1[0-5])/.test(e.message) && !/416/.test(e.message)) break; // 404 등은 재시도 의미 없음
        await sleep(Math.min(1000 * 2 ** (attempt - 1), 8000));
      }
    }
  }
  const msg = lastErr instanceof Error ? lastErr.message : String(lastErr);
  throw new DownloadError(`${path.basename(task.dest)} 다운로드 실패: ${msg}`, task);
}

/** 여러 파일을 동시에 받기 (기본 8개). 진행 상황을 phase 이름과 함께 알림 */
export async function downloadAll(phase: string, tasks: FileTask[], onProgress: ProgressFn = () => {}, opts: { concurrency?: number; signal?: AbortSignal; quick?: boolean } = {}): Promise<{ downloaded: number; skipped: number }> {
  // 같은 목적지가 두 번 나오면 하나로
  const signal = opts.signal ?? globalSignal;
  const uniq = [...new Map(tasks.map(t => [path.resolve(t.dest), t])).values()];
  const total = uniq.length;
  const bytesTotal = uniq.reduce((s, t) => s + (t.size ?? 0), 0);
  let done = 0, bytesDone = 0, downloaded = 0, skipped = 0;
  let lastEmit = 0;
  const emit = (current?: string, force = false) => {
    const now = Date.now();
    if (!force && now - lastEmit < 100) return;
    lastEmit = now;
    onProgress({ phase, done, total, bytesDone, bytesTotal, current });
  };
  emit(undefined, true);

  let next = 0;
  const errors: Error[] = [];
  const worker = async () => {
    while (next < uniq.length && errors.length === 0) {
      if (signal?.aborted) { errors.push(new DownloadError('취소했어요.')); break; }
      const t = uniq[next++];
      let fileBytes = 0;
      const r = await downloadFile(t, n => { fileBytes += n; bytesDone += n; emit(path.basename(t.dest)); }, signal, opts.quick)
        .catch(e => { errors.push(e); return null; });
      if (r === 'skipped') { skipped++; bytesDone += t.size ?? 0; }
      else if (r === 'downloaded') { downloaded++; if (t.size !== undefined) bytesDone += t.size - fileBytes; }
      done++;
      emit(path.basename(t.dest), true);
    }
  };
  await Promise.all(Array.from({ length: Math.min(opts.concurrency ?? 8, uniq.length || 1) }, worker));
  if (errors.length) throw errors[0];
  return { downloaded, skipped };
}

/** JSON 을 받아오기 (해시가 주어지면 검증 후 캐시 파일에 저장) */
export async function fetchJson<T = any>(url: string, cache?: { dest: string; sha1?: string; size?: number }): Promise<T> {
  if (cache) {
    await downloadFile({ urls: [url], dest: cache.dest, sha1: cache.sha1, size: cache.size });
    return JSON.parse(await fs.readFile(cache.dest, 'utf8'));
  }
  if (!url.startsWith('https://')) throw new DownloadError(`HTTPS 가 아닌 주소는 받지 않아요: ${url}`);
  let lastErr: unknown;
  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
    try {
      const res = await fetch(url, { headers: { 'User-Agent': USER_AGENT, Accept: 'application/json' } });
      if (!res.ok) throw new DownloadError(`HTTP ${res.status} (${url})`);
      return (await res.json()) as T;
    } catch (e) { lastErr = e; await sleep(1000 * attempt); }
  }
  throw lastErr;
}
