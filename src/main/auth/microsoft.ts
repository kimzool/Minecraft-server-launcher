// Microsoft 정품 로그인
// 흐름: Microsoft OAuth (PKCE 인증 코드, 예비로 기기 코드) → Xbox Live → XSTS → Minecraft
// - 런처는 비밀번호를 받지 않습니다. 로그인은 기본 브라우저의 Microsoft 공식 화면에서만 합니다.
// - 클라이언트 시크릿 없음 (공개 클라이언트). 클라이언트 ID 는 공개 값입니다.
import { createHash, randomBytes } from 'node:crypto';
import http from 'node:http';
import { AddressInfo } from 'node:net';

export const CLIENT_ID = 'aee64027-ca04-4ee1-9152-6c1782cbb041';
const AUTHORITY = 'https://login.microsoftonline.com/consumers/oauth2/v2.0';
const SCOPE = 'XboxLive.signin offline_access';
const UA = 'KimzoolmonLauncher/0.2.3';

/** 사용자에게 보여 줄 한국어 오류 */
export class AuthError extends Error {
  constructor(message: string, public readonly code: string, public readonly helpUrl?: string) { super(message); }
}

export interface MsTokens { accessToken: string; refreshToken: string; expiresAt: number }
export interface McSession {
  uuid: string;
  name: string;
  /** Minecraft 액세스 토큰 — 메모리에만 두고 파일·로그에 쓰지 않음 */
  accessToken: string;
  expiresAt: number;
  xuid?: string;
}

const b64url = (b: Buffer) => b.toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

async function postForm(url: string, form: Record<string, string>): Promise<any> {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': UA },
    body: new URLSearchParams(form),
  });
  const json: any = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new AuthError(msErrorMessage(json.error, json.error_description), json.error || `http_${res.status}`);
    throw err;
  }
  return json;
}

function msErrorMessage(code?: string, desc?: string): string {
  switch (code) {
    case 'invalid_grant': return '로그인이 만료됐어요. 다시 로그인해 주세요.';
    case 'access_denied': return '로그인을 취소했어요.';
    case 'expired_token': return '로그인 시간이 지났어요. 다시 시도해 주세요.';
    case 'invalid_client':
    case 'unauthorized_client': return '런처 설정 문제로 로그인할 수 없어요. 관리자에게 알려 주세요. (앱 등록 설정)';
    default: return `Microsoft 로그인 중 오류가 났어요. (${code ?? '알 수 없음'})`;
  }
}

function tokensFrom(json: any): MsTokens {
  return { accessToken: json.access_token, refreshToken: json.refresh_token, expiresAt: Date.now() + (json.expires_in ?? 3600) * 1000 };
}

// ── 1) PKCE 인증 코드 방식 (기본) ─────────────────────────
/**
 * 127.0.0.1 의 임시 포트로 잠깐 서버를 열고, 기본 브라우저로 Microsoft 로그인 화면을 엽니다.
 * 로그인이 끝나면 브라우저가 http://localhost:<포트> 로 돌아오고, 그 코드를 토큰으로 바꿉니다.
 */
/**
 * prompt: 'select_account' 는 브라우저에 로그인된 계정을 고르게 하고,
 * 'login' 은 브라우저에 남은 Microsoft 로그인을 무시하고 이메일·비밀번호를 새로 받습니다.
 * 이미 계정이 있을 때 [다른 계정 추가]는 'login' 을 써야, 브라우저가 첫 계정으로 자동 로그인해
 * 같은 계정이 다시 등록되는 일이 없어요.
 */
export async function loginWithBrowser(openBrowser: (url: string) => Promise<void> | void, signal?: AbortSignal, timeoutMs = 5 * 60_000, prompt: 'select_account' | 'login' = 'select_account'): Promise<MsTokens> {
  const verifier = b64url(randomBytes(32));
  const challenge = b64url(createHash('sha256').update(verifier).digest());
  const state = b64url(randomBytes(16));

  const server = http.createServer();
  await new Promise<void>((res, rej) => { server.once('error', rej); server.listen(0, '127.0.0.1', () => res()); });
  const port = (server.address() as AddressInfo).port;
  const redirectUri = `http://localhost:${port}`;

  try {
    const codePromise = new Promise<string>((resolve, reject) => {
      const timer = setTimeout(() => reject(new AuthError('로그인 시간이 지났어요. 다시 시도해 주세요.', 'timeout')), timeoutMs);
      signal?.addEventListener('abort', () => { clearTimeout(timer); reject(new AuthError('로그인을 취소했어요.', 'cancelled')); });
      server.on('request', (req, res) => {
        const url = new URL(req.url || '/', redirectUri);
        if (url.pathname !== '/') { res.writeHead(404).end(); return; }
        const done = (ok: boolean, msg: string) => {
          res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
          res.end(`<!doctype html><meta charset="utf-8"><title>김줄몬</title><body style="font-family:'Malgun Gothic',sans-serif;background:#f6efe2;color:#2b2a27;display:grid;place-items:center;height:100vh;margin:0"><div style="text-align:center"><h2>${ok ? '로그인 완료!' : '로그인하지 못했어요'}</h2><p>${msg}</p></div></body>`);
        };
        if (url.searchParams.get('state') !== state) { done(false, '잘못된 요청이에요. 런처에서 다시 시도해 주세요.'); return; }
        const err = url.searchParams.get('error');
        if (err) { done(false, '런처로 돌아가 다시 시도해 주세요.'); clearTimeout(timer); reject(new AuthError(msErrorMessage(err), err)); return; }
        const code = url.searchParams.get('code');
        if (!code) { done(false, '런처로 돌아가 다시 시도해 주세요.'); return; }
        done(true, '이 창을 닫고 김줄몬 런처로 돌아가세요.');
        clearTimeout(timer);
        resolve(code);
      });
    });

    const authUrl = `${AUTHORITY}/authorize?` + new URLSearchParams({
      client_id: CLIENT_ID, response_type: 'code', redirect_uri: redirectUri, scope: SCOPE,
      code_challenge: challenge, code_challenge_method: 'S256', state, prompt,
    });
    await openBrowser(authUrl);
    const code = await codePromise;
    return tokensFrom(await postForm(`${AUTHORITY}/token`, {
      client_id: CLIENT_ID, grant_type: 'authorization_code', code, redirect_uri: redirectUri, code_verifier: verifier, scope: SCOPE,
    }));
  } finally {
    server.close();
  }
}

// ── 2) 기기 코드 방식 (예비) ──────────────────────────────
export interface DeviceCodeInfo { userCode: string; verificationUri: string; expiresIn: number }

export async function loginWithDeviceCode(onCode: (info: DeviceCodeInfo) => void, signal?: AbortSignal): Promise<MsTokens> {
  const dc = await postForm(`${AUTHORITY}/devicecode`, { client_id: CLIENT_ID, scope: SCOPE });
  onCode({ userCode: dc.user_code, verificationUri: dc.verification_uri, expiresIn: dc.expires_in });
  let interval = (dc.interval ?? 5) * 1000;
  const deadline = Date.now() + dc.expires_in * 1000;
  while (Date.now() < deadline) {
    await new Promise(r => setTimeout(r, interval));
    if (signal?.aborted) throw new AuthError('로그인을 취소했어요.', 'cancelled');
    try {
      return tokensFrom(await postForm(`${AUTHORITY}/token`, {
        client_id: CLIENT_ID, grant_type: 'urn:ietf:params:oauth:grant-type:device_code', device_code: dc.device_code,
      }));
    } catch (e) {
      const code = (e as AuthError).code;
      if (code === 'authorization_pending') continue;
      if (code === 'slow_down') { interval += 5000; continue; }
      throw e;
    }
  }
  throw new AuthError('로그인 시간이 지났어요. 다시 시도해 주세요.', 'expired_token');
}

export async function refreshMs(refreshToken: string): Promise<MsTokens> {
  return tokensFrom(await postForm(`${AUTHORITY}/token`, { client_id: CLIENT_ID, grant_type: 'refresh_token', refresh_token: refreshToken, scope: SCOPE }));
}

// ── 3) Xbox Live → XSTS → Minecraft ───────────────────────
async function postJson(url: string, body: unknown, headers: Record<string, string> = {}): Promise<{ status: number; json: any }> {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'User-Agent': UA, ...headers },
    body: JSON.stringify(body),
  });
  return { status: res.status, json: await res.json().catch(() => ({})) };
}

const XSTS_ERRORS: Record<string, [string, string?]> = {
  '2148916233': ['이 Microsoft 계정에는 Xbox 프로필이 없어요. Xbox 사이트에서 프로필을 먼저 만들어 주세요.', 'https://www.xbox.com/live'],
  '2148916235': ['이 계정의 국가에서는 Xbox 로그인을 쓸 수 없어요.'],
  '2148916236': ['Xbox에서 본인(성인) 인증을 한 번 마쳐야 해요. Xbox 사이트에 로그인해서 인증을 진행해 주세요.', 'https://www.xbox.com/ko-KR/live'],
  '2148916237': ['Xbox에서 본인(성인) 인증을 한 번 마쳐야 해요. Xbox 사이트에 로그인해서 인증을 진행해 주세요.', 'https://www.xbox.com/ko-KR/live'],
  '2148916238': ['만 18세 미만 계정은 보호자가 Microsoft 가족 그룹에 추가해야 해요.', 'https://account.microsoft.com/family'],
  '2148916227': ['이 Microsoft 계정은 Xbox 이용이 제한되어 있어요.'],
  '2148916229': ['보호자 설정에서 온라인 멀티플레이가 막혀 있어요. 보호자에게 Xbox 개인정보·온라인 안전 설정을 바꿔 달라고 해 주세요.', 'https://account.xbox.com/Settings'],
};

export async function minecraftLogin(msAccessToken: string): Promise<McSession> {
  // Xbox Live
  const xbl = await postJson('https://user.auth.xboxlive.com/user/authenticate', {
    Properties: { AuthMethod: 'RPS', SiteName: 'user.auth.xboxlive.com', RpsTicket: `d=${msAccessToken}` },
    RelyingParty: 'http://auth.xboxlive.com', TokenType: 'JWT',
  });
  if (xbl.status !== 200) throw new AuthError('Xbox 로그인에 실패했어요. 잠시 후 다시 시도해 주세요.', `xbl_${xbl.status}`);
  const uhs = xbl.json.DisplayClaims?.xui?.[0]?.uhs;

  // XSTS
  const xsts = await postJson('https://xsts.auth.xboxlive.com/xsts/authorize', {
    Properties: { SandboxId: 'RETAIL', UserTokens: [xbl.json.Token] },
    RelyingParty: 'rp://api.minecraftservices.com/', TokenType: 'JWT',
  });
  if (xsts.status !== 200) {
    const x = String(xsts.json.XErr ?? '');
    const [msg, url] = XSTS_ERRORS[x] ?? [`Xbox 인증에 실패했어요. (오류 ${x || xsts.status})`];
    throw new AuthError(msg, `xsts_${x || xsts.status}`, url);
  }

  // Minecraft
  const mc = await postJson('https://api.minecraftservices.com/authentication/login_with_xbox', {
    identityToken: `XBL3.0 x=${uhs};${xsts.json.Token}`,
  });
  if (mc.status === 403 || mc.status === 401) {
    // 새 앱이 Mojang 승인(allow list)을 받기 전에는 여기서 거절됩니다.
    throw new AuthError('이 런처가 아직 Mojang의 승인을 기다리고 있어요. 승인이 끝나면 로그인할 수 있어요.', 'mc_app_not_approved');
  }
  if (mc.status !== 200) throw new AuthError(`마인크래프트 로그인에 실패했어요. (오류 ${mc.status})`, `mc_${mc.status}`);
  const mcToken: string = mc.json.access_token;
  const auth = { Authorization: `Bearer ${mcToken}`, 'User-Agent': UA };

  // 프로필 (자바 에디션 소유 확인 겸)
  const prof = await fetch('https://api.minecraftservices.com/minecraft/profile', { headers: auth });
  if (prof.status === 404) {
    throw new AuthError('이 계정에는 마인크래프트 자바 에디션이 없어요. 게임패스 이용자라면 공식 마인크래프트 런처로 자바 에디션을 한 번 실행한 뒤 다시 시도해 주세요.', 'no_profile', 'https://www.minecraft.net/ko-kr/store/minecraft-java-bedrock-edition-pc');
  }
  if (!prof.ok) throw new AuthError(`프로필을 불러오지 못했어요. (오류 ${prof.status})`, `profile_${prof.status}`);
  const p: any = await prof.json();

  return { uuid: p.id, name: p.name, accessToken: mcToken, expiresAt: Date.now() + (mc.json.expires_in ?? 86400) * 1000, xuid: xbl.json.DisplayClaims?.xui?.[0]?.xid };
}
