// 김줄몬 런처 — Electron 메인 프로세스
// 창 만들기, 화면과의 통로(IPC), 설치 엔진 연결
import { app, BrowserWindow, clipboard, ipcMain, shell } from 'electron';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { LAUNCHER, makePaths } from './config';
import { Progress, setAbortSignal } from './install/download';
import { installAll } from './install/index';
import { defaultEnabledGroups, loadManifest, Manifest, validateManifest } from './install/modpack';
import { loadNews } from './news';
import { loadSettings, maxRamMB, recommendedRamMB, saveSettings, totalMemoryMB } from './settings';
import { pingServer } from './status';
import { redact, redactHome } from './util/logsafe';
import { initLogger, log, tailLog } from './util/logger';

const paths = makePaths();
const RENDERER = path.join(__dirname, '..', '..', 'renderer');
const BUNDLED = path.join(__dirname, '..', '..', 'bundled'); // 주소가 정해지기 전까지 쓰는 내장 manifest·공지
let win: BrowserWindow | null = null;
let journey: AbortController | null = null;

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
    const groups = settings.enabledGroups ?? defaultEnabledGroups(manifest);
    log('INFO', `설치 시작: 팩 ${manifest.packVersion}, 전체 검사 ${fullCheck}`);
    const r = await installAll(paths, {
      manifest, enabledGroups: groups, fullCheck,
      onProgress: p => { const now = Date.now(); if (now - last > 120 || p.done === p.total) { last = now; send({ ...p, step: 'download' }); } },
    });
    log('INFO', `설치 완료: ${r.version.id}, 모드 새로 받음 ${r.modpack.downloaded}, 삭제 ${r.modpack.removed.length}`);
    if (r.modpack.unknownMods.length) log('WARN', `확인 안 된 모드: ${r.modpack.unknownMods.join(', ')}`);
    send({ phase: '준비 완료', step: 'done' });
    return { ok: true, packVersion: manifest.packVersion, unknownMods: r.modpack.unknownMods, removed: r.modpack.removed };
  } catch (e) {
    log('ERROR', `설치 실패: ${(e as Error).stack || e}`);
    return { ok: false, error: friendlyError(e) };
  } finally {
    journey = null;
    setAbortSignal(undefined);
  }
}

function registerIpc() {
  ipcMain.handle('app:info', async () => {
    const m = await cachedManifest();
    return {
      name: LAUNCHER.displayName, version: app.getVersion(), serverAddress: m?.server.address || LAUNCHER.serverAddress,
      packVersion: m?.packVersion ?? null, minecraft: LAUNCHER.minecraft, discordUrl: LAUNCHER.discordUrl,
      memory: { totalMB: totalMemoryMB(), recommendedMB: recommendedRamMB(), maxMB: maxRamMB() },
      loginReady: false, // 5단계(Azure 승인 후)에 연결
    };
  });
  ipcMain.handle('settings:get', () => loadSettings(paths));
  ipcMain.handle('settings:save', (_e, s) => saveSettings(paths, s ?? {}));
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
    const on = new Set(s.enabledGroups ?? defaultEnabledGroups(m));
    return m.optionalGroups.map(g => ({ ...g, enabled: on.has(g.id) }));
  });
  ipcMain.handle('journey:start', async () => {
    const r = await runInstall(false);
    if (!r.ok) return r;
    // 로그인 확인과 게임 실행·서버 접속은 5·6단계에서 연결합니다.
    return { ...r, launched: false, message: '여행 준비가 끝났어요! 로그인과 게임 실행은 다음 업데이트에서 연결돼요.' };
  });
  ipcMain.handle('journey:cancel', () => { journey?.abort(); return true; });
  ipcMain.handle('fix:repair', () => runInstall(true));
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
