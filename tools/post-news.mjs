#!/usr/bin/env node
// ═══════════════════════════════════════════════════════════════
// 김줄몬 런처 — 공지 올리기 도구 (관리자용)
// 명령어 한 줄로 디스코드(웹후크)와 GitHub 의 news.json 에 같은 공지를 올립니다.
//
//   node tools/post-news.mjs --tag 이벤트 --title "주말 이로치 2배" --body "토·일 이틀 동안..." --news ..\kimzoolmon-launcher\news.json --git
//
// 옵션
//   --tag      공지 | 새 지방 | 이벤트 | 업데이트   (기본: 공지)
//   --title    제목 (필수)
//   --body     내용, 또는 --body-file 내용.txt
//   --link     https 링크 (선택)
//   --pin      맨 위에 고정
//   --news     news.json 경로 (GitHub 저장소를 받아 둔 폴더 안)
//   --git      news.json 을 git commit + push 까지 함
//   --no-discord   디스코드에는 올리지 않음
//
// 디스코드 웹후크 주소는 비밀 값이라 코드에 넣지 않습니다.
// 이 PC 에만 환경 변수로 한 번 저장해 두세요 (명령 프롬프트):
//   setx KIMZOOL_DISCORD_WEBHOOK "https://discord.com/api/webhooks/...."
// (런처 프로그램 안에는 절대 넣지 마세요)
// ═══════════════════════════════════════════════════════════════
import { execFileSync } from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';

const argv = process.argv.slice(2);
const args = {};
for (let i = 0; i < argv.length; i++) {
  if (!argv[i].startsWith('--')) continue;
  const k = argv[i].slice(2), v = argv[i + 1];
  if (v === undefined || v.startsWith('--')) args[k] = true; else { args[k] = v; i++; }
}

const TAGS = ['공지', '새 지방', '이벤트', '업데이트'];
const COLORS = { '공지': 0x2f5d50, '새 지방': 0x3e7cb1, '이벤트': 0xe07a3f, '업데이트': 0x8a6d3b };
const tag = args.tag || '공지';
if (!TAGS.includes(tag)) { console.error(`✖ --tag 는 ${TAGS.join(', ')} 중 하나예요.`); process.exit(1); }
if (!args.title) { console.error('✖ --title 이 필요해요.'); process.exit(1); }
const body = args['body-file'] ? (await fs.readFile(args['body-file'], 'utf8')).trim() : (args.body || '');
if (args.link && !String(args.link).startsWith('https://')) { console.error('✖ --link 는 https 주소만 돼요.'); process.exit(1); }
if (!args.news) { console.error('✖ --news (news.json 경로) 가 필요해요.'); process.exit(1); }

const now = new Date();
const kst = new Date(now.getTime() + 9 * 3600e3).toISOString().slice(0, 10); // 한국 날짜
const item = {
  id: `${kst}-${now.getTime().toString(36)}`,
  date: kst, tag, title: String(args.title), body,
  ...(args.pin ? { pinned: true } : {}),
  ...(args.link ? { link: String(args.link) } : {}),
};

// 1) news.json 갱신
const newsPath = path.resolve(args.news);
let news = { schema: 1, items: [] };
try { news = JSON.parse(await fs.readFile(newsPath, 'utf8')); } catch { /* 처음 */ }
news.items = [item, ...(news.items || [])].slice(0, 100);
await fs.writeFile(newsPath, JSON.stringify(news, null, 2) + '\n');
console.log(`✔ news.json 에 추가: [${tag}] ${item.title}`);

// 2) 디스코드
if (!args['no-discord']) {
  const hook = process.env.KIMZOOL_DISCORD_WEBHOOK;
  if (!hook || !/^https:\/\/(?:canary\.|ptb\.)?discord(?:app)?\.com\/api\/webhooks\//.test(hook)) {
    console.error('⚠ KIMZOOL_DISCORD_WEBHOOK 환경 변수가 없거나 디스코드 웹후크 주소가 아니라서 디스코드에는 올리지 않았어요.');
  } else {
    const res = await fetch(hook + '?wait=true', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: '김줄몬',
        allowed_mentions: { parse: [] }, // @everyone 등 멘션 막기
        embeds: [{ title: `[${tag}] ${item.title}`.slice(0, 256), description: body.slice(0, 4000), color: COLORS[tag], ...(item.link ? { url: item.link } : {}), footer: { text: kst } }],
      }),
    });
    if (res.ok) console.log('✔ 디스코드에 올렸어요.');
    else console.error(`✖ 디스코드 전송 실패: HTTP ${res.status}`);
  }
}

// 3) GitHub
if (args.git) {
  const cwd = path.dirname(newsPath);
  const git = (...a) => execFileSync('git', a, { cwd, stdio: 'inherit' });
  git('add', path.basename(newsPath));
  git('commit', '-m', `공지: ${item.title}`);
  git('push');
  console.log('✔ GitHub 에 올렸어요. 런처는 다음 실행(또는 새로고침) 때 표시해요.');
} else {
  console.log('  GitHub 에 반영하려면 --git 을 붙이거나 news.json 을 직접 커밋·푸시하세요.');
}
