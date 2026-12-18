// 서버 로그 한 줄 → 무슨 일인지 알아내기
//   칭호가 이름 앞에 붙어요:  <[한울의 첫 발자국] TomNook2nk> 안녕
//                           [♛ 한울의 정복자] TomNook2nk joined the game
//   그래서 플레이어 이름은 "마지막 단어" 로 읽어요.

const HEAD = /^\[\d{2}:\d{2}:\d{2}\] \[Server thread\/INFO\]: (.*)$/;
const NAME = '[A-Za-z0-9_]{2,16}';

// 플레이어가 죽었을 때의 바닐라 문구 시작 부분
const DEATH = [
  'was ', 'died', 'drowned', 'blew up', 'hit the ground', 'fell ', 'went up in flames', 'went off with a bang',
  'burned to death', 'tried to swim in lava', 'suffocated', 'starved', 'froze to death', 'withered away',
  'experienced kinetic energy', 'discovered the floor was lava', 'walked into', "didn't want to live",
  'left the confines', 'is no more', 'was squished',
];

/** 칭호 떼기: "[AFK] [♛ 한울의 정복자] TomNook2nk" → { name, title: '♛ 한울의 정복자' } */
export function splitName(s) {
  const parts = s.trim().split(' ');
  const name = parts.pop();
  const rest = parts.join(' ').replace(/\[AFK\]\s*/g, '').trim();
  const title = rest.replace(/^\[(.*)\]$/, '$1').trim();
  return { name, title };
}

/**
 * @param {string} line 로그 한 줄
 * @param {Set<string>} online 지금 접속 중인 이름 (소문자) — 죽음 메시지를 알아볼 때 써요
 * @returns {null | {type, name?, title?, text?, adv?}}
 */
export function parseLine(line, online = new Set()) {
  const h = line.match(HEAD);
  if (!h) return null;
  let msg = h[1];

  // 채팅: 칭호가 < > 안에 있거나 앞에 있어요. (가끔 [Not Secure] 도 붙어요)
  //   <[한울의 첫 발자국] TomNook2nk> 안녕
  //   [ ♛ 한울의 정복자 ] <TomNook2nk> 안녕
  let m = msg.match(/^((?:\[[^\]]*\]\s*)*)<([^<>]+)> (.*)$/);
  if (m) {
    const { name, title: inner } = splitName(m[2]);
    if (!new RegExp(`^${NAME}$`).test(name)) return null;
    const outer = [...m[1].matchAll(/\[([^\]]*)\]/g)].map((x) => x[1].trim()).filter((x) => x && !/^(Not Secure|AFK)$/i.test(x));
    return { type: 'chat', name, title: outer.join(' ') || inner, text: m[3] };
  }

  m = msg.match(new RegExp(`^(.*?)(${NAME}) joined the game$`));
  if (m) return { type: 'join', ...splitName(`${m[1]}${m[2]}`) };
  m = msg.match(new RegExp(`^(.*?)(${NAME}) left the game$`));
  if (m) return { type: 'leave', ...splitName(`${m[1]}${m[2]}`) };

  m = msg.match(new RegExp(`^(.*?)(${NAME}) has (made the advancement|reached the goal|completed the challenge) \\[(.+)\\]$`));
  if (m) return { type: 'advancement', ...splitName(`${m[1]}${m[2]}`), kind: m[3], adv: m[4] };

  if (/^Done \([\d.,]+s\)! For help/.test(msg)) return { type: 'start' };
  if (msg === 'Stopping the server') return { type: 'stop' };

  // 죽음: 접속 중인 플레이어 이름으로 시작하고, 죽음 문구가 이어질 때만 (NPC·트레이너 죽음은 "Named entity ..." 라 걸러져요)
  m = msg.match(new RegExp(`^(${NAME}) (.+)$`));
  if (m && online.has(m[1].toLowerCase()) && DEATH.some((d) => m[2].startsWith(d)) && !/ lost connection/.test(msg)) {
    return { type: 'death', name: m[1], text: msg };
  }
  return null;
}
