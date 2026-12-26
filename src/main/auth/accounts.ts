// 계정 저장·전환·로그아웃
// - Microsoft 새로고침 토큰만 저장하고, Windows 보안 저장(DPAPI, Electron safeStorage)으로 암호화합니다.
//   이 PC 의 이 Windows 사용자만 풀 수 있어요. 다른 PC 로 파일을 복사해도 쓸 수 없습니다.
// - Minecraft 토큰(24시간)은 메모리에만 둡니다.
import { safeStorage } from 'electron';
import fs from 'node:fs/promises';
import path from 'node:path';
import { Paths } from '../config';
import { AuthError, McSession, minecraftLogin, MsTokens, refreshMs } from './microsoft';

interface StoredAccount { uuid: string; name: string; refresh: string /* 암호화된 base64 */ }
interface Store { active: string | null; accounts: StoredAccount[] }

export interface AccountView { uuid: string; name: string; active: boolean }
export interface AddedAccount extends AccountView { existed: boolean }

const sessions = new Map<string, McSession>(); // uuid → 메모리 세션
const file = (p: Paths) => path.join(p.launcherData, 'accounts.dat');

function ensureCrypto() {
  if (!safeStorage.isEncryptionAvailable()) throw new AuthError('이 컴퓨터에서 로그인 정보를 안전하게 저장할 수 없어요.', 'no_secure_storage');
}
const enc = (s: string) => { ensureCrypto(); return safeStorage.encryptString(s).toString('base64'); };
const dec = (s: string) => { ensureCrypto(); return safeStorage.decryptString(Buffer.from(s, 'base64')); };

async function read(p: Paths): Promise<Store> {
  try {
    const s = JSON.parse(await fs.readFile(file(p), 'utf8'));
    return { active: s.active ?? null, accounts: Array.isArray(s.accounts) ? s.accounts : [] };
  } catch { return { active: null, accounts: [] }; }
}
// accounts.dat 를 읽고-고치고-쓰는 작업은 한 번에 하나씩만 합니다.
// 예전에는 [여행 떠나기]의 토큰 갱신(네트워크 대기)이 오래된 목록을 들고 있다가 그대로 덮어써서,
// 그 사이에 추가·전환한 계정이 사라질 수 있었어요.
let queue: Promise<unknown> = Promise.resolve();
function locked<T>(fn: () => Promise<T>): Promise<T> {
  const run = queue.then(fn, fn);
  queue = run.catch(() => undefined);
  return run;
}

async function write(p: Paths, s: Store) {
  await fs.mkdir(p.launcherData, { recursive: true });
  const tmp = file(p) + '.tmp';
  await fs.writeFile(tmp, JSON.stringify(s));
  await fs.rename(tmp, file(p));
}

export async function listAccounts(p: Paths): Promise<AccountView[]> {
  const s = await read(p);
  return s.accounts.map(a => ({ uuid: a.uuid, name: a.name, active: a.uuid === s.active }));
}

/** 새로 로그인한 Microsoft 토큰으로 마인크래프트 계정을 확인하고 저장 */
export async function addAccount(p: Paths, ms: MsTokens): Promise<AddedAccount> {
  const session = await minecraftLogin(ms.accessToken);
  return locked(async () => {
    const s = await read(p);
    const i = s.accounts.findIndex(a => a.uuid === session.uuid);
    const entry = { uuid: session.uuid, name: session.name, refresh: enc(ms.refreshToken) };
    // 이미 있는 계정이면 순서를 지키며 그 자리만 새로 고칩니다 (다른 계정은 그대로).
    if (i >= 0) s.accounts[i] = entry; else s.accounts.push(entry);
    s.active = session.uuid;
    await write(p, s);
    sessions.set(session.uuid, session);
    return { uuid: session.uuid, name: session.name, active: true, existed: i >= 0 };
  });
}

export function switchAccount(p: Paths, uuid: string) {
  return locked(async () => {
    const s = await read(p);
    if (!s.accounts.some(a => a.uuid === uuid)) throw new AuthError('그 계정을 찾지 못했어요.', 'no_account');
    s.active = uuid;
    await write(p, s);
  });
}

export function logout(p: Paths, uuid: string) {
  return locked(async () => {
    const s = await read(p);
    s.accounts = s.accounts.filter(a => a.uuid !== uuid);
    if (s.active === uuid) s.active = s.accounts[0]?.uuid ?? null;
    sessions.delete(uuid);
    await write(p, s);
  });
}

/** [여행 떠나기] 직전: 지금 계정의 유효한 마인크래프트 세션 (필요하면 자동 갱신) */
export async function activeSession(p: Paths): Promise<McSession> {
  const s = await read(p);
  const acc = s.accounts.find(a => a.uuid === s.active);
  if (!acc) throw new AuthError('먼저 Microsoft 계정으로 로그인해 주세요.', 'not_logged_in');
  const cached = sessions.get(acc.uuid);
  if (cached && cached.expiresAt - Date.now() > 10 * 60_000) return cached;

  // [변경] 저장된 로그인 정보를 풀지 못하면(Windows 계정이 바뀌었거나 런처 데이터 폴더가 바뀐 경우) 다시 로그인하도록 안내
  let refresh: string;
  try { refresh = dec(acc.refresh); }
  catch { throw new AuthError('저장된 로그인 정보를 열 수 없어요. 계정 메뉴에서 이 계정을 로그아웃한 뒤 다시 로그인해 주세요.', 'relogin'); }
  let ms: MsTokens;
  try { ms = await refreshMs(refresh); }
  catch (e) {
    if ((e as AuthError).code === 'invalid_grant') throw new AuthError('로그인이 만료됐어요. 계정 메뉴에서 다시 로그인해 주세요.', 'relogin');
    throw e;
  }
  const session = await minecraftLogin(ms.accessToken);
  // 새로고침 토큰은 쓸 때마다 바뀔 수 있으니 다시 저장. 닉네임이 바뀌었으면 함께 반영.
  // 네트워크를 기다리는 동안 다른 계정이 추가·전환됐을 수 있으니 파일을 새로 읽고 이 계정만 고칩니다.
  await locked(async () => {
    const now = await read(p);
    const cur = now.accounts.find(a => a.uuid === acc.uuid);
    if (!cur) return; // 그 사이 로그아웃함
    cur.refresh = enc(ms.refreshToken);
    cur.name = session.name;
    await write(p, now);
  });
  sessions.set(acc.uuid, session);
  return session;
}
