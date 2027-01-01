// 김줄몬 런처 — Electron 메인 프로세스
// 창 만들기, 화면과의 통로(IPC), 설치 엔진 연결
import { app, BrowserWindow, clipboard, ipcMain, shell } from 'electron';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { LAUNCHER, makePaths } from './config';
import { Progress, setAbortSignal } from './install/download';
import { installAll } from './install/index';
import { resolveEnabledGroups, loadManifest, Manifest, validateManifest } from './install/modpack';
import { loadNews } from './news';
import { loadSettings, maxRamMB, recommendedRamMB, saveSettings, totalMemoryMB } from './settings';
import { pingServer } from './status';
import { activeSession, addAccount, listAccounts, logout, switchAccount } from './auth/accounts';
import { AuthError, loginWithBrowser, loginWithDeviceCode } from './auth/microsoft';
import { GameProcess, launchGame } from './launch';
import { ensureServerListed } from './servers';
import { ensureKeybinds } from './options';
import { redact, redactHome } from './util/logsafe';
import { initLogger, log, tailLog } from './util/logger';

const paths = makePaths();
const RENDERER = path.join(__dirname, '..', '..', 'renderer');
const BUNDLED = path.join(__dirname, '..', '..', 'bundled'); // 주소가 정해지기 전까지 쓰는 내장 manifest·공지
let win: BrowserWindow | null = null;
let journey: AbortController | null = null;
let loginAbort: AbortController | null = null;
let game: GameProcess | null = null;

// 런처는 한 번에 하나만
if (!app.requestSingleInstanceLock()) app.quit();
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });

function createWindow() {
  win = new BrowserWindow({
    width: 1120, height: 700, minWidth: 960, minHeight: 620,
    title: LAUNCHER.displayName,
    icon: path.join(RENDERER, 'assets', 'kimzoolmon-ball.png'),
    backgroundColor: '#f6efe2',
    show: false,
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, '..', 'preload', 'index.js'),
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      webSecurity: true,
      spellcheck: false,
    },
  });
  win.removeMenu();
  win.once('ready-to-show', () => win?.show());
  // 화면 안에서 다른 페이지로 이동하거나 새 창을 여는 것을 막고, https 링크만 기본 브라우저로 엶
  win.webContents.on('will-navigate', e => e.preventDefault());
  win.webContents.setWindowOpenHandler(({ url }) => { if (url.startsWith('https://')) shell.openExternal(url); return { action: 'deny' }; });
  win.loadFile(path.join(RENDERER, 'index.html'));
  // 개발용: 각 화면을 캡처해서 저장 (CBV_SHOT_DIR 이 있을 때만, 배포판에서는 동작 안 함)
  if (!app.isPackaged && process.env.CBV_SHOT_DIR) win.webContents.once('did-finish-load', () => devScreenshots(process.env.CBV_SHOT_DIR!));
}

async function devScreenshots(dir: string) {
  const w = win!;
  const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
  await fs.mkdir(dir, { recursive: true });
  await wait(2500);
  for (const page of ['home', 'news', 'settings', 'fix']) {
    await w.webContents.executeJavaScript(`document.querySelector('.tab[data-page="${page}"]').click()`);
    await wait(900);
    await fs.writeFile(path.join(dir, `${page}.png`), (await w.webContents.capturePage()).toPNG());
  }
  if (process.env.CBV_SHOT_LOGIN) {
    await w.webContents.executeJavaScript(`document.querySelector('.tab[data-page="home"]').click(); document.querySelector('#account-btn').click()`);
    await wait(1500);
    await fs.writeFile(path.join(dir, 'login.png'), (await w.webContents.capturePage()).toPNG());
    await w.webContents.executeJavaScript(`document.querySelector('#login-device').click()`);
    await wait(4000);
    await fs.writeFile(path.join(dir, 'login-code.png'), (await w.webContents.capturePage()).toPNG());
    await w.webContents.executeJavaScript(`document.querySelector('#login-cancel').click()`);
  }
  if (process.env.CBV_SHOT_JOURNEY) {
    await w.webContents.executeJavaScript(`document.querySelector('.tab[data-page="home"]').click(); document.querySelector('#go').click()`);
    await wait(Number(process.env.CBV_SHOT_JOURNEY));
    await fs.writeFile(path.join(dir, 'home-progress.png'), (await w.webContents.capturePage()).toPNG());
    while (journey) await wait(500);
    await wait(500);
    await fs.writeFile(path.join(dir, 'home-done.png'), (await w.webContents.capturePage()).toPNG());
  }
  app.quit();
}

// ── manifest ────────────────────────────────────────────
const manifestCache = () => path.join(paths.launcherData, 'manifest-cache.json');

async function getManifest(): Promise<Manifest> {
  if (LAUNCHER.manifestUrl) {
    try {
      const m = await loadManifest(LAUNCHER.manifestUrl);
      await fs.mkdir(paths.launcherData, { recursive: true });
      await fs.writeFile(manifestCache(), JSON.stringify(m));
      return m;
    } catch (e) {
      log('WARN', `manifest 받기 실패, 저장해 둔 것 사용: ${(e as Error).message}`);
      try { return validateManifest(JSON.parse(await fs.readFile(manifestCache(), 'utf8'))); }
      catch { return loadManifest(path.join(BUNDLED, 'manifest.json')); }
    }
  }
  // manifest 주소(GitHub)를 아직 정하지 않았으면 런처에 내장된 manifest 사용
  return loadManifest(path.join(BUNDLED, 'manifest.json'));
}

async function cachedManifest(): Promise<Manifest | null> {
  try { return validateManifest(JSON.parse(await fs.readFile(manifestCache(), 'utf8'))); }
  catch { return loadManifest(path.join(BUNDLED, 'manifest.json')).catch(() => null); }
}

function authErrorView(e: unknown): { error: string; helpUrl?: string; code?: string } {
  if (e instanceof AuthError) return { error: e.message, helpUrl: e.helpUrl, code: e.code };
  const msg = e instanceof Error ? e.message : String(e);
  if (/fetch failed|ENOTFOUND|ECONNRESET|ETIMEDOUT|EAI_AGAIN/i.test(msg)) return { error: '인터넷 연결을 확인하고 다시 시도해 주세요.' };
  return { error: `로그인 중 오류가 났어요: ${msg}` };
}

function friendlyError(e: unknown): string {
  const msg = e instanceof Error ? e.message : String(e);
  if (/취소/.test(msg)) return '여행 준비를 취소했어요.';
  if (/fetch failed|ENOTFOUND|ECONNRESET|ETIMEDOUT|EAI_AGAIN|network/i.test(msg)) return '인터넷 연결이 불안정해요. 연결을 확인하고 다시 눌러 주세요. 받던 파일은 이어서 받아요.';
  if (/ENOSPC/.test(msg)) return '디스크 공간이 부족해요. 약 2GB 이상 비워 주세요.';
  if (/EPERM|EACCES|EBUSY/.test(msg)) return '파일을 쓸 수 없어요. 게임이 켜져 있다면 끄고, 백신 프로그램이 막고 있지 않은지 확인해 주세요.';
  if (/해시/.test(msg)) return '받은 파일이 손상됐어요. 다시 눌러 주세요. 계속되면 [문제 해결 → 게임 파일 검사]를 해 주세요.';
  return msg;
}

// ── 여행 떠나기 ─────────────────────────────────────────
async function runInstall(fullCheck: boolean) {
  if (journey) throw new Error('이미 진행 중이에요.');
  journey = new AbortController();
  setAbortSignal(journey.signal);
  const send = (p: Partial<Progress> & { phase: string; step?: string }) => win?.webContents.send('journey:progress', p);
  let last = 0;
  try {
    send({ phase: '업데이트 확인 중', step: 'check' });
    const manifest = await getManifest();
    const settings = await loadSettings(paths);
    const groups = resolveEnabledGroups(manifest, settings.enabledGroups, settings.seenGroups);
    log('INFO', `설치 시작: 팩 ${manifest.packVersion}, 전체 검사 ${fullCheck}`);
    const r = await installAll(paths, {
      manifest, enabledGroups: groups, fullCheck,
      onProgress: p => { const now = Date.now(); if (now - last > 120 || p.done === p.total) { last = now; send({ ...p, step: 'download' }); } },
    });
    await ensureServerListed(paths.game, manifest.server.name || LAUNCHER.displayName, manifest.server.address || LAUNCHER.serverAddress, LAUNCHER.legacyServerAddresses).catch(() => {});
    log('INFO', `설치 완료: ${r.version.id}, 모드 새로 받음 ${r.modpack.downloaded}, 삭제 ${r.modpack.removed.length}`);
    if (r.modpack.unknownMods.length) log('WARN', `확인 안 된 모드: ${r.modpack.unknownMods.join(', ')}`);
    send({ phase: '준비 완료', step: 'done' });
    return { ok: true as const, packVersion: manifest.packVersion, unknownMods: r.modpack.unknownMods, removed: r.modpack.removed, install: r, manifest };
  } catch (e) {
    log('ERROR', `설치 실패: ${(e as Error).stack || e}`);
    return { ok: false as const, error: friendlyError(e) };
  } finally {
    journey = null;
    setAbortSignal(undefined);
  }
}

/** [변경] 디스코드 초대 주소는 discord.gg / discord.com 의 https 주소만 씀 */
function safeDiscord(u: unknown): string {
  return typeof u === 'string' && /^https:\/\/(discord\.gg|discord\.com)\/[A-Za-z0-9/_-]+$/.test(u) ? u : '';
}

function registerIpc() {
  ipcMain.handle('app:info', async () => {
    const m = await cachedManifest();
    return {
      name: LAUNCHER.displayName, version: app.getVersion(), serverAddress: m?.server.address || LAUNCHER.serverAddress,
      packVersion: m?.packVersion ?? null, minecraft: LAUNCHER.minecraft, discordUrl: safeDiscord(m?.server.discord) || LAUNCHER.discordUrl,
      memory: { totalMB: totalMemoryMB(), recommendedMB: recommendedRamMB(), maxMB: maxRamMB() },
      loginReady: true,
    };
  });
  ipcMain.handle('settings:get', () => loadSettings(paths));
  ipcMain.handle('settings:save', async (_e, s) => {
    // [변경] 선택 묶음을 저장하면, 이때 화면에 있던 묶음을 함께 기록
    const next = { ...(s ?? {}) };
    if (Array.isArray(next.enabledGroups)) {
      const m = await cachedManifest().catch(() => null);
      if (m) next.seenGroups = m.optionalGroups.map(g => g.id);
    }
    return saveSettings(paths, next);
  });
  ipcMain.handle('server:status', async () => {
    const m = await cachedManifest();
    const devOverride = !app.isPackaged ? process.env.CBV_SERVER_ADDRESS : undefined; // 개발 테스트용
    return pingServer(devOverride || m?.server.address || LAUNCHER.serverAddress);
  });
  ipcMain.handle('news:get', () => loadNews(paths, LAUNCHER.newsUrl, path.join(BUNDLED, 'news.json')));
  ipcMain.handle('pack:groups', async () => {
    const m = await cachedManifest();
    const s = await loadSettings(paths);
    if (!m) return [];
    const on = new Set(resolveEnabledGroups(m, s.enabledGroups, s.seenGroups));
    return m.optionalGroups.map(g => ({ ...g, enabled: on.has(g.id) }));
  });
  ipcMain.handle('journey:start', async () => {
    if (game) return { ok: false, error: '게임이 이미 켜져 있어요.' };
    // 1) 로그인 확인 (필요하면 토큰 자동 갱신)
    const send = (p: object) => win?.webContents.send('journey:progress', p);
    send({ phase: '로그인 확인 중', step: 'check' });
    let session;
    try { session = await activeSession(paths); }
    catch (e) { return { ok: false, needLogin: (e as AuthError).code === 'not_logged_in' || (e as AuthError).code === 'relogin', ...authErrorView(e) }; }
    // 2) 업데이트 확인·설치
    const r = await runInstall(false);
    if (!r.ok) return r;
    // 3) 게임 실행 + 서버 바로 접속
    send({ phase: '게임 실행 중', step: 'launch' });
    const settings = await loadSettings(paths);
    const serverAddress = r.manifest.server.address || LAUNCHER.serverAddress;
    // 게임 안 [멀티플레이] 목록 맨 위에 김줄몬 서버를 넣어 둠 (실패해도 게임은 실행)
    // 게임 설정 한 번만 맞춤: 셰이더 새로고침 F9, 한국어, 처음 실행 때 소리·자동 점프·밝기
    await ensureKeybinds(paths.game)
      .then(x => { if (x.length) log('INFO', `게임 설정 맞춤: ${x.join(', ')}`); })
      .catch(e => log('WARN', `단축키 설정 실패: ${(e as Error).message}`));
    await ensureServerListed(paths.game, r.manifest.server.name || LAUNCHER.displayName, serverAddress, LAUNCHER.legacyServerAddresses)
      .then(x => { if (x !== 'kept') log('INFO', `멀티플레이 목록: 김줄몬 서버 ${x === 'added' ? '추가' : '맨 위로 이동'}`); })
      .catch(e => log('WARN', `멀티플레이 목록 저장 실패: ${(e as Error).message}`));
    try {
      game = await launchGame({
        paths, version: r.install.version, vanillaId: r.manifest.minecraft, java: r.install.java, session, settings,
        serverAddress, launcherVersion: app.getVersion(),
      }, m => log('INFO', m));
    } catch (e) {
      log('ERROR', `게임 실행 실패: ${(e as Error).message}`);
      return { ok: false, error: '게임을 실행하지 못했어요. [문제 해결 → 게임 파일 검사]를 해 본 뒤 다시 눌러 주세요.' };
    }
    const started = Date.now();
    if (settings.hideOnLaunch) setTimeout(() => { if (game) win?.hide(); }, 4000);
    game.exited.then(code => {
      const quick = Date.now() - started < 60_000;
      log(code === 0 ? 'INFO' : 'WARN', `게임 종료 (코드 ${code})`);
      game = null;
      win?.show();
      if (code !== 0) win?.webContents.send('game:crashed', { quick });
      win?.webContents.send('game:exited', { code });
    });
    return { ok: true, launched: true, unknownMods: r.unknownMods, message: `${session.name} 님, 좋은 여행 되세요! 게임을 켜는 중이에요.` };
  });
  ipcMain.handle('journey:cancel', () => { journey?.abort(); return true; });

  // ── 계정 ──
  ipcMain.handle('accounts:list', () => listAccounts(paths));
  ipcMain.handle('accounts:login', async (_e, mode: 'browser' | 'device') => {
    loginAbort?.abort();
    loginAbort = new AbortController();
    const signal = loginAbort.signal;
    try {
      const ms = mode === 'device'
        ? await loginWithDeviceCode(info => win?.webContents.send('auth:device-code', info), signal)
        : await loginWithBrowser(url => shell.openExternal(url), signal, undefined,
            // 계정이 이미 있으면 [다른 계정 추가]: 브라우저에 남은 첫 계정으로 자동 로그인되지 않게 새로 입력받기
            (await listAccounts(paths)).length ? 'login' : 'select_account');
      const acc = await addAccount(paths, ms);
      log('INFO', `로그인: ${acc.name}${acc.existed ? ' (이미 등록된 계정)' : ''}`);
      win?.show(); win?.focus();
      return { ok: true, account: acc };
    } catch (e) {
      log('WARN', `로그인 실패: ${(e as AuthError).code ?? ''} ${(e as Error).message}`);
      return { ok: false, ...authErrorView(e) };
    } finally { if (loginAbort?.signal === signal) loginAbort = null; }
  });
  ipcMain.handle('clipboard:write', (_e, text: string) => { if (typeof text === 'string' && text.length < 200) clipboard.writeText(text); });
  ipcMain.handle('accounts:cancel-login', () => { loginAbort?.abort(); return true; });
  ipcMain.handle('accounts:switch', (_e, uuid: string) => switchAccount(paths, String(uuid)));
  ipcMain.handle('accounts:logout', (_e, uuid: string) => logout(paths, String(uuid)));
  ipcMain.handle('fix:repair', async () => { const r = await runInstall(true); return r.ok ? { ok: true, packVersion: r.packVersion, unknownMods: r.unknownMods } : r; });
  ipcMain.handle('fix:clear-cache', async () => {
    let removed = 0;
    const walk = async (dir: string) => {
      for (const ent of await fs.readdir(dir, { withFileTypes: true }).catch(() => [])) {
        const p = path.join(dir, ent.name);
        if (ent.isDirectory()) await walk(p);
        else if (ent.name.endsWith('.part')) { await fs.rm(p, { force: true }); removed++; }
      }
    };
    await walk(paths.shared); await walk(path.join(paths.game, 'mods')); await walk(paths.runtime);
    await fs.rm(path.join(paths.launcherData, 'news-cache.json'), { force: true });
    log('INFO', `캐시 삭제: ${removed}개`);
    return { removed };
  });
  ipcMain.handle('fix:log', () => tailLog(300));
  ipcMain.handle('fix:report', async () => {
    const m = await cachedManifest();
    const s = await loadSettings(paths);
    const report = [
      `# ${LAUNCHER.displayName} 오류 보고서`,
      `시간: ${new Date().toISOString()}`,
      `런처: ${app.getVersion()} · 팩: ${m?.packVersion ?? '없음'} · MC ${LAUNCHER.minecraft} · Fabric ${m?.loader.version ?? LAUNCHER.fabricLoader}`,
      `운영체제: ${os.type()} ${os.release()} ${process.arch} · 메모리 ${totalMemoryMB()}MB · CPU ${os.cpus()[0]?.model ?? '?'}`,
      `설정: RAM ${s.ramMB}MB, ${s.width}x${s.height}${s.fullscreen ? ' 전체화면' : ''}, 선택 모드 ${JSON.stringify(s.enabledGroups)}`,
      '', '## 최근 로그', tailLog(100),
    ].join('\n');
    const safe = redactHome(redact(report), os.homedir());
    clipboard.writeText(safe);
    return { copied: true, length: safe.length };
  });
  ipcMain.handle('open:game-folder', async () => { await fs.mkdir(paths.game, { recursive: true }); return shell.openPath(paths.game); });
  ipcMain.handle('open:external', (_e, url: string) => { if (typeof url === 'string' && url.startsWith('https://')) return shell.openExternal(url); });
}

app.whenReady().then(() => {
  initLogger(paths.logs);
  log('INFO', `런처 시작 ${app.getVersion()} (${process.platform} ${process.arch})`);
  registerIpc();
  createWindow();
});
app.on('window-all-closed', () => app.quit());
