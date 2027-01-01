// 김줄몬 런처 — 화면 동작
// window.kimzool 은 preload 에서 열어 둔 안전한 함수 모음입니다.
// 보안: 서버에서 받은 글(공지 등)은 항상 textContent 로 넣습니다 (innerHTML 금지).
'use strict';
const api = window.kimzool;
const $ = sel => document.querySelector(sel);
const $$ = sel => [...document.querySelectorAll(sel)];

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
let toastTimer;
function toast(msg) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), Math.max(2600, msg.length * 70));
}
const gb = mb => (mb / 1024).toFixed(mb % 1024 ? 1 : 0) + 'GB';
const mbText = b => (b / 1048576).toFixed(b > 104857600 ? 0 : 1) + 'MB';

// ── 탭 ─────────────────────────────────────────────
function showPage(name) {
  $$('.tab').forEach(t => t.classList.toggle('active', t.dataset.page === name));
  $$('.page').forEach(p => p.classList.toggle('active', p.id === 'page-' + name));
  if (name === 'fix') refreshLog();
  if (name === 'settings') loadSettings();
}
$$('.tab').forEach(t => t.addEventListener('click', () => showPage(t.dataset.page)));
$$('[data-goto]').forEach(b => b.addEventListener('click', () => showPage(b.dataset.goto)));

// ── 기본 정보 · 서버 상태 ───────────────────────────
let info = null;
async function loadInfo() {
  info = await api.getInfo();
  $('#pack-version').textContent = info.packVersion ? `모드팩 ${info.packVersion}` : '';
  // [변경] 디스코드 버튼: 주소가 있을 때만 보임
  for (const id of ['#discord-btn', '#discord-fix']) $(id).classList.toggle('hidden', !info.discordUrl);
}
async function refreshStatus() {
  const pill = $('#server-status');
  const label = pill.querySelector('span');
  try {
    const s = await api.getServerStatus();
    pill.classList.toggle('online', s.online);
    pill.classList.toggle('offline', !s.online);
    label.textContent = s.online
      ? `서버 열림 · ${s.players.online}/${s.players.max}명${s.latencyMs != null ? ` · ${s.latencyMs}ms` : ''}`
      : '서버 닫힘 · 잠시 후 다시 확인해요';
  } catch {
    pill.classList.remove('online'); pill.classList.add('offline');
    label.textContent = '서버 상태를 확인하지 못했어요';
  }
}

// ── 소식 ───────────────────────────────────────────
const TAG_CLASS = { '공지': 't-notice', '새 지방': 't-region', '이벤트': 't-event', '업데이트': 't-update' };
let news = [];
function newsCard(item, full) {
  const c = el('article', 'news-card');
  const tag = el('span', 'tag ' + (TAG_CLASS[item.tag] || ''), item.tag);
  c.append(tag);
  if (item.pinned) c.append(el('span', 'pin', '📌'));
  c.append(el('span', 'date', item.date.replace(/-/g, '.')));
  c.append(el('div', 'title', item.title));
  if (item.body) c.append(el('div', 'body', item.body));
  if (full && item.link) {
    const more = el('button', 'link-btn more', '자세히 보기 ›');
    more.addEventListener('click', () => api.openExternal(item.link));
    c.append(more);
  }
  return c;
}
function sortNews(items) {
  return [...items].sort((a, b) => (b.pinned - a.pinned) || b.date.localeCompare(a.date));
}
let newsFilter = '';
function renderNews() {
  const home = $('#home-news');
  home.replaceChildren(...sortNews(news).slice(0, 3).map(i => newsCard(i, false)));
  if (!news.length) home.replaceChildren(el('p', 'empty', '아직 소식이 없어요.'));
  const list = $('#news-list');
  const shown = sortNews(news).filter(i => !newsFilter || i.tag === newsFilter);
  list.replaceChildren(...shown.map(i => newsCard(i, true)));
  if (!shown.length) list.replaceChildren(el('p', 'empty', '이 분류의 소식이 없어요.'));
}
async function loadNews() {
  try {
    const r = await api.getNews();
    news = r.items;
    $('#news-offline').classList.toggle('hidden', !r.offline);
  } catch { news = []; }
  renderNews();
}
$$('#news-filters .chip').forEach(c => c.addEventListener('click', () => {
  newsFilter = c.dataset.tag;
  $$('#news-filters .chip').forEach(x => x.classList.toggle('active', x === c));
  renderNews();
}));

// ── 여행 떠나기 ────────────────────────────────────
let busy = false;
function setBusy(b, label) {
  busy = b;
  $('#go').disabled = b;
  $('#go .go-label').textContent = label || '여행 떠나기';
  $('#repair').disabled = b;
  $('#progress').classList.toggle('hidden', !b);
}
function setMsg(text, kind) {
  const m = $('#go-msg');
  m.textContent = text || '';
  m.className = 'go-msg' + (kind ? ' ' + kind : '');
}
api.onProgress(p => {
  $('#progress-phase').textContent = p.step === 'download' ? `${p.phase} 받는 중` : p.phase;
  $('#progress-count').textContent = p.total ? `${p.done}/${p.total}` : '';
  $('#progress-bytes').textContent = p.bytesTotal ? `${mbText(p.bytesDone)} / ${mbText(p.bytesTotal)}` : '';
  const pct = p.bytesTotal ? p.bytesDone / p.bytesTotal : p.total ? p.done / p.total : 0;
  $('#progress-fill').style.width = Math.max(2, Math.min(100, pct * 100)) + '%';
});
async function runJourney(fn, label) {
  if (busy) return;
  setBusy(true, label);
  setMsg('');
  try {
    const r = await fn();
    if (r.ok) {
      setMsg(r.message || '모든 파일이 정상이에요.', 'ok');
      if (r.unknownMods && r.unknownMods.length) toast(`직접 넣은 모드 ${r.unknownMods.length}개가 있어요. 서버 접속이 안 되면 빼 주세요.`);
      loadInfo();
    } else setMsg(r.error, 'error');
  } catch (e) {
    setMsg('알 수 없는 오류가 났어요. [문제 해결 → 오류 보고서 복사]로 알려 주세요.', 'error');
  } finally { setBusy(false); }
}
$('#go').addEventListener('click', startJourney);
async function startJourney() {
  if (busy) return;
  setBusy(true, '여행 준비 중…');
  setMsg('');
  let r;
  try { r = await api.startJourney(); }
  catch { r = { ok: false, error: '알 수 없는 오류가 났어요. [문제 해결 → 오류 보고서 복사]로 알려 주세요.' }; }
  setBusy(false);
  if (r.ok) {
    setMsg(r.message, 'ok');
    if (r.launched) { $('#go').disabled = true; $('#go .go-label').textContent = '여행 중…'; }
    if (r.unknownMods && r.unknownMods.length) toast(`직접 넣은 모드 ${r.unknownMods.length}개가 있어요. 서버 접속이 안 되면 빼 주세요.`);
    loadInfo();
  } else if (r.needLogin) {
    setMsg(r.error, 'error');
    openLogin('browser', true);
  } else setMsg(r.error, 'error');
}
api.on('game:exited', () => { $('#go').disabled = false; $('#go .go-label').textContent = '여행 떠나기'; });
api.on('game:crashed', p => setMsg(p.quick
  ? '게임이 켜지자마자 꺼졌어요. [문제 해결 → 오류 보고서 복사]로 디스코드에 알려 주세요.'
  : '게임이 예기치 않게 꺼졌어요. 계속되면 [문제 해결 → 오류 보고서 복사]로 알려 주세요.', 'error'));

// ── 계정 ───────────────────────────────────────────
let accounts = [];
async function refreshAccounts() {
  accounts = await api.listAccounts();
  const active = accounts.find(a => a.active);
  $('#account-btn').classList.toggle('logged-out', !active);
  $('#account-name').textContent = active ? active.name : '로그인';
  $('#avatar').textContent = active ? active.name[0].toUpperCase() : '?';
  $('#account-list').replaceChildren(...accounts.map(a => {
    const row = el('div', 'acc-row');
    const pick = el('button', 'menu-item');
    pick.append(el('span', 'avatar', a.name[0].toUpperCase()), el('span', '', a.name));
    if (a.active) pick.append(el('span', 'check', '✓'));
    pick.addEventListener('click', async () => { await api.switchAccount(a.uuid); closeMenu(); refreshAccounts(); toast(`${a.name} 계정으로 바꿨어요.`); });
    const out = el('button', 'out', '로그아웃');
    out.addEventListener('click', async () => { await api.logout(a.uuid); refreshAccounts(); toast(`${a.name} 계정에서 로그아웃했어요.`); });
    row.append(pick, out);
    return row;
  }));
  $('#add-account').textContent = accounts.length ? '＋ 다른 계정 추가' : '＋ Microsoft 계정으로 로그인';
}
const closeMenu = () => $('#account-menu').classList.add('hidden');
$('#account-btn').addEventListener('click', e => {
  e.stopPropagation();
  if (!accounts.length) { openLogin('browser'); return; }
  $('#account-menu').classList.toggle('hidden');
});
document.addEventListener('click', e => { if (!e.target.closest('.account-wrap')) closeMenu(); });
$('#add-account').addEventListener('click', () => { closeMenu(); openLogin('browser'); });

let continueAfterLogin = false;
let loginMode = 'browser';
function showLoginError(r) {
  $('#login-browser').classList.add('hidden');
  $('#login-code').classList.add('hidden');
  $('#login-error').classList.remove('hidden');
  $('#login-error-text').textContent = r.error;
  const help = $('#login-help');
  help.classList.toggle('hidden', !r.helpUrl);
  help.onclick = () => r.helpUrl && api.openExternal(r.helpUrl);
  $('#login-retry').classList.remove('hidden');
}
async function openLogin(mode, thenContinue = false) {
  loginMode = mode;
  continueAfterLogin = thenContinue || continueAfterLogin;
  $('#login-modal').classList.remove('hidden');
  $('#login-error').classList.add('hidden');
  $('#login-retry').classList.add('hidden');
  $('#login-browser').classList.toggle('hidden', mode !== 'browser');
  $('#login-code').classList.add('hidden');
  const r = await api.login(mode);
  if ($('#login-modal').classList.contains('hidden')) return; // 닫음
  if (r.ok) {
    $('#login-modal').classList.add('hidden');
    await refreshAccounts();
    if (r.account.existed && accounts.length > 1) toast(`${r.account.name} 계정은 이미 등록돼 있어요. 다른 계정을 추가하려면 Microsoft 로그인 화면에서 그 계정의 이메일로 로그인해 주세요.`);
    else toast(`${r.account.name} 님, 환영해요!`);
    if (continueAfterLogin) { continueAfterLogin = false; setMsg(''); startJourney(); }
  } else if (r.code !== 'cancelled') showLoginError(r);
}
api.on('auth:device-code', info => {
  $('#login-browser').classList.add('hidden');
  $('#login-code').classList.remove('hidden');
  $('#code-url').textContent = info.verificationUri;
  $('#code-url').onclick = () => api.openExternal(info.verificationUri);
  $('#code-value').textContent = info.userCode;
  $('#code-copy').onclick = () => { api.copyText(info.userCode); toast('코드를 복사했어요.'); };
});
$('#login-device').addEventListener('click', async () => { await api.cancelLogin(); openLogin('device'); });
$('#login-retry').addEventListener('click', () => openLogin(loginMode));
$('#login-cancel').addEventListener('click', () => { api.cancelLogin(); continueAfterLogin = false; $('#login-modal').classList.add('hidden'); });
$('#cancel').addEventListener('click', () => api.cancelJourney());

// ── 설정 ───────────────────────────────────────────
async function loadSettings() {
  const s = await api.getSettings();
  if (!info) await loadInfo();
  const ram = $('#ram');
  ram.max = info.memory.maxMB;
  ram.value = s.ramMB;
  $('#ram-out').textContent = gb(s.ramMB);
  $('#ram-min').textContent = '1GB';
  $('#ram-max').textContent = gb(info.memory.maxMB);
  $('#ram-rec').textContent = `추천 ${gb(info.memory.recommendedMB)}`;
  $('#ram-hint').textContent = `이 컴퓨터의 메모리는 ${gb(info.memory.totalMB)}예요. 코블몬 서버에는 ${gb(info.memory.recommendedMB)}를 추천해요.`;
  $('#width').value = s.width; $('#height').value = s.height;
  $('#fullscreen').checked = s.fullscreen;
  $('#hideOnLaunch').checked = s.hideOnLaunch;
  $('#jvmArgs').value = s.jvmArgs;
  const groups = await api.getOptionalGroups();
  const box = $('#groups');
  if (!groups.length) { box.replaceChildren(el('p', 'empty', '선택 모드가 없어요.')); return; }
  box.replaceChildren(...groups.map(g => {
    const row = el('label', 'switch-row');
    const text = el('span', '', g.name);
    if (g.description) text.append(el('span', 'group-desc', g.description));
    const cb = el('input', 'switch'); cb.type = 'checkbox'; cb.checked = g.enabled; cb.dataset.group = g.id;
    row.append(text, cb);
    return row;
  }));
}
$('#ram').addEventListener('input', e => { $('#ram-out').textContent = gb(Number(e.target.value)); });
$('#save').addEventListener('click', async () => {
  const s = await api.saveSettings({
    ramMB: Number($('#ram').value),
    width: Number($('#width').value), height: Number($('#height').value),
    fullscreen: $('#fullscreen').checked, hideOnLaunch: $('#hideOnLaunch').checked,
    jvmArgs: $('#jvmArgs').value,
    enabledGroups: $$('#groups input[data-group]').filter(c => c.checked).map(c => c.dataset.group),
  });
  $('#jvmArgs').value = s.jvmArgs;
  toast('설정을 저장했어요.');
});
$('#open-folder').addEventListener('click', () => api.openGameFolder());

// ── 문제 해결 ──────────────────────────────────────
async function refreshLog() {
  const log = $('#log');
  log.textContent = await api.readLog();
  log.scrollTop = log.scrollHeight;
}
$('#refresh-log').addEventListener('click', refreshLog);
$('#repair').addEventListener('click', () => { showPage('home'); runJourney(api.repair, '파일 검사 중…'); });
$('#clear-cache').addEventListener('click', async () => { const r = await api.clearCache(); toast(`캐시를 지웠어요 (임시 파일 ${r.removed}개).`); });
$('#copy-report').addEventListener('click', async () => { await api.copyReport(); toast('오류 보고서를 복사했어요. 디스코드에 붙여 넣어 주세요.'); });

// ── 시작 ───────────────────────────────────────────
loadInfo().then(refreshStatus);
refreshAccounts();
loadNews();
setInterval(refreshStatus, 60_000);

// [변경] 디스코드 초대 링크를 기본 브라우저로 엶
for (const id of ['#discord-btn', '#discord-fix']) $(id).addEventListener('click', () => { if (info && info.discordUrl) api.openExternal(info.discordUrl); });
