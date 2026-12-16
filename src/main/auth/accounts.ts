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

const sessions = new Map<string, McSession>(); // uuid → 메모리 세션
const file = (p: Paths) => path.join(p.launcherData, 'accounts.dat');

function ensureCrypto() {
  if (!safeStorage.isEncryptionAvailable()) throw new AuthError('이 컴퓨터에서 로그인 정보를 안전하게 저장할 수 없어요.', 'no_secure_storage');
}
const enc = (s: string) => { ensureCrypto(); return safeStorage.encryptString(s).toString('base64'); };
const dec = (s: string) => { ensureCrypto(); return safeStorage.decryptString(Buffer.from(s, 'base64')); };

async function read(p: Paths): Promise<Store> {
  try { return JSON.parse(await fs.readFile(file(p), 'utf8')); } catch { return { active: null, accounts: [] }; }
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
export async function addAccount(p: Paths, ms: MsTokens): Promise<AccountView> {
  const session = await minecraftLogin(ms.accessToken);
  const s = await read(p);
  s.accounts = s.accounts.filter(a => a.uuid !== session.uuid);
  s.accounts.push({ uuid: session.uuid, name: session.name, refresh: enc(ms.refreshToken) });
  s.active = session.uuid;
  await write(p, s);
  sessions.set(session.uuid, session);
  return { uuid: session.uuid, name: session.name, active: true };
}

export async function switchAccount(p: Paths, uuid: string) {
  const s = await read(p);
  if (!s.accounts.some(a => a.uuid === uuid)) throw new AuthError('그 계정을 찾지 못했어요.', 'no_account');
  s.active = uuid;
  await write(p, s);
}

export async function logout(p: Paths, uuid: string) {
  const s = await read(p);
  s.accounts = s.accounts.filter(a => a.uuid !== uuid);
  if (s.active === uuid) s.active = s.accounts[0]?.uuid ?? null;
  sessions.delete(uuid);
  await write(p, s);
}

/** [여행 떠나기] 직전: 지금 계정의 유효한 마인크래프트 세션 (필요하면 자동 갱신) */
export async function activeSession(p: Paths): Promise<McSession> {
  const s = await read(p);
  const acc = s.accounts.find(a => a.uuid === s.active);
  if (!acc) throw new AuthError('먼저 Microsoft 계정으로 로그인해 주세요.', 'not_logged_in');
  const cached = sessions.get(acc.uuid);
  if (cached && cached.expiresAt - Date.now() > 10 * 60_000) return cached;

  let ms: MsTokens;
  try { ms = await refreshMs(dec(acc.refresh)); }
  catch (e) {
    if ((e as AuthError).code === 'invalid_grant') throw new AuthError('로그인이 만료됐어요. 계정 메뉴에서 다시 로그인해 주세요.', 'relogin');
    throw e;
  }
  const session = await minecraftLogin(ms.accessToken);
  // 새로고침 토큰은 쓸 때마다 바뀔 수 있으니 다시 저장. 닉네임이 바뀌었으면 함께 반영
  acc.refresh = enc(ms.refreshToken);
  acc.name = session.name;
  await write(p, s);
  sessions.set(acc.uuid, session);
  return session;
}
