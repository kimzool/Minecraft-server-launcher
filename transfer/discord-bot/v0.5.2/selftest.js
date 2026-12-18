// 디스코드 없이 돌려 보는 자체 점검:  npm run check
import assert from 'node:assert/strict';
import { parsePatch, splitPatch, countItems } from './patchnote.js';
import { parseKst, fmt } from './time.js';
import { splitText } from './theme.js';
import { render, validate, newsItemFor } from './features/render.js';
import { commands } from './commands.js';
import { config } from './config.js';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

// 패치노트 분류
const g = parsePatch(`지방: 네온시티와 5번 도로가 열렸어요
체육관: 네온시티 체육관 (전기 타입) 도전 가능
🐞 광장 분수 물이 넘치던 문제 수정
[추가]
- 여행 수첩 스탬프 페이지
· 칭호 10종
분류 없는 줄`);
assert.deepEqual(g.region, ['네온시티와 5번 도로가 열렸어요']);
assert.deepEqual(g.gym, ['네온시티 체육관 (전기 타입) 도전 가능']);
assert.deepEqual(g.fix, ['광장 분수 물이 넘치던 문제 수정']);
assert.deepEqual(g.add, ['여행 수첩 스탬프 페이지', '칭호 10종', '분류 없는 줄']);
assert.equal(countItems(g), 6);

// 긴 패치노트: 잘리지 않고 나뉘는지
const big = Array.from({ length: 600 }, (_, i) => `수정: ${i}번째 문제를 고쳤어요 — 아주 긴 설명이 붙어 있어요`).join('\n');
const bg = parsePatch(big);
const pages = splitPatch(bg, 3900);
assert.ok(pages.length > 1, '여러 쪽으로 나뉨');
assert.ok(pages.every((p) => p.length <= 3900), '쪽마다 한도 이하');
for (let i = 0; i < 600; i++) assert.ok(pages.join('\n').includes(`${i}번째 문제`), `${i} 빠지지 않음`);
const draft = { kind: 'patch', authorName: '김줄', data: { version: 'v9', title: '큰 업데이트', raw: big } };
const embeds = render(draft);
assert.equal(embeds.length, pages.length);
for (const e of embeds) assert.ok(JSON.stringify(e.toJSON()).length < 6000 + 500);
assert.ok(newsItemFor(draft).body.length > 0);

// 한 줄이 엄청 긴 글
assert.ok(splitText('가'.repeat(10000), 3900).every((p) => p.length <= 3900));

// 시간 읽기
const now = new Date('2026-12-17T06:00:00Z'); // 한국 15:00
assert.equal(fmt(parseKst('18:00', now)), '2026-12-17 18:00');
assert.equal(fmt(parseKst('14:00', now)), '2026-12-18 14:00');
assert.equal(fmt(parseKst('12-20 18:00', now)), '2026-12-20 18:00');
assert.equal(fmt(parseKst('2027-01-02 09:05', now)), '2027-01-02 09:05');
assert.equal(fmt(parseKst('1/3 10:00', now)), '2027-01-03 10:00');
assert.equal(parseKst('2-30 10:00', now), null);
assert.equal(parseKst('내일', now), null);

// 검사
assert.ok(validate({ kind: 'notice', data: { title: '', body: '' } }).length === 2);
assert.ok(validate({ kind: 'event', data: { name: 'a', start: '2026-12-20T00:00:00Z', end: '2026-12-19T00:00:00Z' } }).length === 1);

assert.equal(commands.length, 7);

// ── 사전예약 ──
config.dataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'kzm-')); // 진짜 data 폴더는 건드리지 않아요
const P = await import('./prereg/prereg.js');
const { panelEmbed, panelButtons, cmdsModal, setupModal, nickModal } = await import('./prereg/ui.js');
// 입력창이 디스코드 글자 수 제한(라벨 45자, 안내문 100자 등)에 걸리지 않는지
for (const m of [cmdsModal(), cmdsModal(['give {player} a 1']), setupModal('x'), setupModal('x', { title: 't', body: 'b', rewardsText: 'r', startText: '12-20 20:00', closeText: '' }), nickModal(), nickModal('Kim')]) m.toJSON();
assert.ok(P.checkNick('Kimzool_01').ok);
assert.ok(!P.checkNick('ab').ok);
assert.ok(!P.checkNick('김줄몬').ok);
assert.ok(!P.checkNick('a'.repeat(17)).ok);
assert.deepEqual(P.parseRewards('- 몬스터볼 20개\n\n· 이상한사탕 3개\n칭호 "첫 여행자"'), ['몬스터볼 20개', '이상한사탕 3개', '칭호 "첫 여행자"']);
const T0 = Date.parse('2026-12-20T11:00:00Z');
assert.ok(P.notStarted({ startAt: '2026-12-20T11:00:00Z' }, T0 - 1));
assert.ok(!P.isOpen({ startAt: '2026-12-20T11:00:00Z' }, T0 - 1));
assert.ok(P.isOpen({ startAt: '2026-12-20T11:00:00Z' }, T0));
assert.ok(P.isOpen({ startAt: null }, T0));
assert.ok(!P.isOpen({ closed: true }, T0));
const ps = P.state();
P.startCampaign(ps, { title: '정식 오픈', body: '', image: '', rewards: ['몬스터볼 20개'], startAt: null, closeAt: null, channelId: '1' });
const u = (i) => ({ id: String(i), username: `user${i}` });
for (let i = 1; i <= 60; i++) P.register(ps, u(i), `Player_${i}`);
assert.equal(P.count(ps), 60);
assert.equal(ps.entries['60'].no, 60);
assert.equal(P.nickOwner(ps, 'player_7', '99'), '7', '대소문자 달라도 같은 닉네임');
assert.equal(P.nickOwner(ps, 'Player_7', '7'), null, '내 닉네임은 괜찮음');
assert.equal(P.register(ps, u(7), 'NewNick').isNew, false);
assert.equal(ps.entries['7'].no, 7);
P.unregister(ps, '3');
assert.equal(P.register(ps, u(3), 'Back').entry.no, 61, '취소 후 다시 예약하면 새 번호');
assert.ok(P.toCsv(ps).startsWith('\uFEFF"번호"'));
assert.equal(P.toNickList(ps).split('\n').length, 60);
const pe = panelEmbed(ps).toJSON();
assert.ok(pe.description.includes('60명이 예약했어요'));
assert.equal(pe.fields[0].value, '· 몬스터볼 20개');
assert.ok(!panelButtons(ps.campaign)[0].toJSON().components[0].disabled);
assert.ok(panelButtons({ closed: true })[0].toJSON().components[0].disabled);
const wait = { ...ps.campaign, startAt: new Date(Date.now() + 3600e3).toISOString() };
assert.ok(panelButtons(wait)[0].toJSON().components[0].disabled, '시작 전엔 버튼 잠김');
assert.ok(panelEmbed(ps, wait).toJSON().description.includes('열려요'));
P.persist();
P.startCampaign(ps, { title: '두 번째', channelId: '1' });
assert.equal(P.count(ps), 0);
assert.equal(fs.readdirSync(path.join(config.dataDir, 'prereg-history')).length, 1, '지난 명단 보관');
assert.deepEqual(P.parseCommands('/give {player} a 1\n# 설명\n\nsay hi'), ['give {player} a 1', 'say hi']);
assert.equal(P.fillCommand('give {player} x {player}', 'Kim'), 'give Kim x Kim');
P.register(ps, u(8), 'Player_8'); assert.equal(P.findByNick(ps, 'PLAYER_8')[0], '8');
fs.rmSync(config.dataDir, { recursive: true, force: true });

// ── 마크 로그 읽기 (실제 서버 로그 모양) ──
const { parseLine } = await import('./mc/parse.js');
const { asciiJson } = await import('./mc/rcon.js');
const L = (x) => `[19:45:18] [Server thread/INFO]: ${x}`;
assert.deepEqual(parseLine(L('<TomNook2nk> .')), { type: 'chat', name: 'TomNook2nk', title: '', text: '.' });
assert.deepEqual(parseLine(L('<[한울의 첫 발자국] TomNook2nk> 안녕 <3')), { type: 'chat', name: 'TomNook2nk', title: '한울의 첫 발자국', text: '안녕 <3' });
assert.deepEqual(parseLine(L('[Not Secure] <hillow00> hi')).name, 'hillow00');
assert.deepEqual(parseLine(L('[ ♛ 한울의 정복자 ] <TomNook2nk> 어잠만')), { type: 'chat', name: 'TomNook2nk', title: '♛ 한울의 정복자', text: '어잠만' });
assert.deepEqual(parseLine(L('[Not Secure] [ ♛ 한울의 정복자 ] <TomNook2nk> hi')).title, '♛ 한울의 정복자');
assert.equal(parseLine(L('✦ [♛ 한울의 정복자] TomNook2nk 님이 들어왔어요')), null);
assert.equal(parseLine(L('[Not Secure] [Server] [chk] heal1 ok')), null);
assert.deepEqual(parseLine(L('[♛ 한울의 정복자] TomNook2nk joined the game')), { type: 'join', name: 'TomNook2nk', title: '♛ 한울의 정복자' });
assert.deepEqual(parseLine(L('[AFK] [♛ 한울의 정복자] TomNook2nk left the game')), { type: 'leave', name: 'TomNook2nk', title: '♛ 한울의 정복자' });
assert.deepEqual(parseLine(L('Steve joined the game')), { type: 'join', name: 'Steve', title: '' });
const adv = parseLine(L('[☂ 빗속의 등대지기] TomNook2nk has reached the goal [협곡 배지]'));
assert.equal(adv.type, 'advancement'); assert.equal(adv.adv, '협곡 배지'); assert.equal(adv.title, '☂ 빗속의 등대지기');
assert.equal(parseLine(L('Done (1.859s)! For help, type "help"')).type, 'start');
assert.equal(parseLine(L('Stopping the server')).type, 'stop');
const on = new Set(['tomnook2nk']);
assert.equal(parseLine(L('TomNook2nk was killed'), on).type, 'death');
assert.equal(parseLine(L('TomNook2nk lost connection: Disconnected'), on), null);
assert.equal(parseLine(L("Named entity TrainerMob['사천왕 서리'/639, l='x'] died: 사천왕 서리 was killed"), on), null);
assert.equal(parseLine(L('Someone was killed'), on), null, '접속 중이 아닌 이름은 무시');
assert.equal(parseLine('[19:45:18] [Worker/INFO]: <a> b'), null);
assert.ok(/^[\x00-\x7f]*$/.test(asciiJson({ text: '[디스코드] 안녕' })));
assert.deepEqual(JSON.parse(asciiJson({ text: '안녕' })), { text: '안녕' });
console.log('✔ 자체 점검 통과');
