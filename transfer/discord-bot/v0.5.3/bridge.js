// 마크 서버 연결 — 💬┃마크-채팅 채널 ↔ 마인크래프트 채팅, 접속·발전과제 알림, 서버에 명령 보내기
//
//   마크 → 디스코드: 서버 로그(logs/latest.log)를 따라 읽어요.
//   디스코드 → 마크: RCON(설정했으면) 또는 run_server.py 의 console_in.txt 에 명령을 한 줄 적어요.
import fs from 'node:fs';
import { ChannelType, EmbedBuilder, escapeMarkdown, Events } from 'discord.js';
import { config } from '../config.js';
import { fmt } from '../time.js';
import { findChannel } from '../guild.js';
import { Rcon, asciiJson } from './rcon.js';
import { LogTail } from './logtail.js';
import { parseLine } from './parse.js';
import { state as decorState, overwritesFor } from '../decor/decorate.js';
import { save as storeSave } from '../store.js';

export const CHANNEL_NAME = '💬┃마크-채팅';
const CHANNEL_TOPIC = '여기에 쓰면 마인크래프트 서버 채팅에 나오고, 서버 채팅·접속·배지 소식도 여기로 와요.';

export const online = new Set();   // 지금 접속 중 (소문자 이름) — 봇이 켜진 뒤 본 것만
const listeners = { join: [] };     // 다른 기능이 "누가 접속했다" 를 듣고 싶을 때
export const onPlayerJoin = (fn) => listeners.join.push(fn);

let rcon = null;
let channel = null;
let outbox = [];
let flushTimer = null;
let lastSendWarn = 0;

export const enabled = () => !!(config.mc.logPath || canSend());
export const canSend = () => !!(config.mc.rconPassword || config.mc.consoleFile);
export const sendMode = () => (config.mc.rconPassword ? 'RCON' : config.mc.consoleFile ? 'console_in.txt' : '없음');

/** 서버에 명령어 보내기 (앞에 / 없이). RCON 이면 서버 답을 돌려줘요, 콘솔 파일이면 null. */
export async function mcCommand(cmd) {
  const line = String(cmd).replace(/[\r\n]+/g, ' ').trim();
  if (!line) return null;
  if (config.mc.rconPassword) {
    rcon ??= new Rcon({ host: config.mc.rconHost, port: config.mc.rconPort, password: config.mc.rconPassword });
    return rcon.command(line);
  }
  if (config.mc.consoleFile) {
    fs.appendFileSync(config.mc.consoleFile, line + '\n', 'utf8');
    return null;
  }
  throw new Error('서버에 명령을 보낼 방법이 없어요 (.env 의 RCON_PASSWORD 또는 MC_CONSOLE_FILE)');
}

/** tellraw 로 모두에게(또는 한 사람에게) 보이는 글 */
export function tellraw(target, parts) {
  return mcCommand(`tellraw ${target} ${asciiJson(['', ...parts])}`);
}

// ── 디스코드로 보내기: 1.5초 모아서 한 번에 (디스코드 제한에 안 걸리게) ──
function post(text) {
  if (!channel) return;
  outbox.push(text);
  if (!flushTimer) flushTimer = setTimeout(flush, 1500);
}
async function flush() {
  flushTimer = null;
  const lines = outbox; outbox = [];
  let chunk = '';
  for (const l of lines) {
    if (chunk.length + l.length + 1 > 1900) { await channel.send({ content: chunk, allowedMentions: { parse: [] } }).catch(() => {}); chunk = ''; }
    chunk += (chunk ? '\n' : '') + l;
  }
  if (chunk) await channel.send({ content: chunk, allowedMentions: { parse: [] } }).catch((e) => console.error('마크-채팅 보내기 실패:', e.message));
}

let guildRef = null;
async function postStatus(up) {
  const ch = guildRef && (await findChannel(guildRef, 'status').catch(() => null));
  if (!ch) return console.log(`서버 ${up ? '켜짐' : '꺼짐'} (📡 서버-상태 채널을 못 찾아서 안 올렸어요)`);
  const e = new EmbedBuilder()
    .setColor(up ? 0x3f8f5b : 0xb8483a)
    .setTitle(up ? '🟢 서버가 열렸어요' : '🔴 서버가 닫혔어요')
    .setDescription(up ? `지금 접속할 수 있어요!\n주소: \`${config.mcAddress}\`` : '점검이나 재시작 중이에요. 다시 열리면 여기서 알려 드릴게요.')
    .setFooter({ text: `${config.mcName} · ${fmt(new Date())}` });
  await ch.send({ embeds: [e], allowedMentions: { parse: [] } }).catch((err) => console.error('서버-상태 알림 실패:', err.message));
}

const md = (s) => escapeMarkdown(String(s)).replace(/@/g, '@\u200b');
const who = (e) => `**${md(e.name)}**${e.title ? ` \`${e.title.replace(/`/g, "'")}\`` : ''}`;

function onLogLine(line) {
  const e = parseLine(line, online);
  if (!e) return;
  if (e.type === 'chat') { online.add(e.name.toLowerCase()); return post(`💬 ${who(e)}: ${md(e.text)}`); }
  if (e.type === 'join') {
    online.add(e.name.toLowerCase());
    post(`🟢 ${who(e)} 님이 여행을 시작했어요`);
    for (const fn of listeners.join) Promise.resolve(fn(e.name)).catch((err) => console.error('접속 처리 실패:', err.message));
    return;
  }
  if (e.type === 'leave') { online.delete(e.name.toLowerCase()); return post(`⚪ ${who(e)} 님이 쉬러 갔어요`); }
  if (e.type === 'advancement') {
    const badge = /배지/.test(e.adv);
    return post(`${badge ? '🏅' : '✨'} ${who(e)} 님이 ${e.kind === 'reached the goal' ? '목표' : e.kind === 'completed the challenge' ? '도전' : '발전과제'} **[${md(e.adv)}]** 달성!`);
  }
  if (e.type === 'death') return post(`💀 ${md(e.text)}`);
  // 서버 켜짐·꺼짐은 마크-채팅이 아니라 📡┃서버-상태 채널로
  if (e.type === 'start') { online.clear(); return postStatus(true); }
  if (e.type === 'stop') { online.clear(); return postStatus(false); }
}

// ── 디스코드 → 마크 ──
async function onDiscordMessage(msg) {
  if (!channel || msg.channelId !== channel.id || msg.author.bot || msg.webhookId || msg.system) return;
  let text = (msg.cleanContent || '').replace(/\s*\n+\s*/g, ' ').trim();
  if (msg.attachments.size) text += `${text ? ' ' : ''}[사진·파일 ${msg.attachments.size}개]`;
  if (msg.stickers?.size) text += `${text ? ' ' : ''}[스티커]`;
  if (!text) {
    if (!msg.content && !msg.attachments.size && Date.now() - lastSendWarn > 600e3) {
      lastSendWarn = Date.now();
      console.error('⚠ 디스코드 글 내용이 비어 있어요. 개발자 포털 → Bot → MESSAGE CONTENT INTENT 를 켜 주세요.');
    }
    return;
  }
  if (text.length > 240) text = text.slice(0, 240) + '…';
  const name = msg.member?.displayName || msg.author.username;
  try {
    await tellraw('@a', [
      { text: '[디스코드] ', color: '#7289DA', bold: true },
      { text: name, color: '#C9CDFB' },
      { text: `: ${text}`, color: 'white' },
    ]);
  } catch (e) {
    await msg.react('⚠️').catch(() => {});
    if (Date.now() - lastSendWarn > 60e3) {
      lastSendWarn = Date.now();
      await msg.reply({ content: `⚠ 마크 서버에 전달하지 못했어요. (서버가 꺼져 있을 수 있어요) — ${e.message}`, allowedMentions: { parse: [] } }).catch(() => {});
    }
  }
}

/** 💬┃마크-채팅 채널 찾기, 없으면 🎒 여행자 광장에 만들기 (여행자 이상 보고 쓰기) */
async function ensureChannel(guild) {
  const found = await findChannel(guild, 'mcchat').catch(() => null);
  if (found) return found;
  const st = decorState();
  const parentId = st.channels.cat_plaza && guild.channels.cache.get(st.channels.cat_plaza) ? st.channels.cat_plaza : null;
  const ow = st.roles.traveler ? overwritesFor('member', guild, st.roles) : undefined; // 꾸미기 전이면 서버 기본 권한 그대로
  const ch = await guild.channels.create({
    name: CHANNEL_NAME, type: ChannelType.GuildText, parent: parentId ?? undefined, topic: CHANNEL_TOPIC,
    ...(ow ? { permissionOverwrites: ow } : {}), rateLimitPerUser: 2, reason: '마크 서버 채팅 연동',
  });
  st.channels.mcchat = ch.id;
  if (!st.created.channels.includes(ch.id)) st.created.channels.push(ch.id);
  storeSave('decor');
  console.log(`✔ ${CHANNEL_NAME} 채널을 만들었어요.`);
  return ch;
}

export async function startBridge(client, guild) {
  if (!enabled()) return;
  guildRef = guild;
  try {
    channel = await ensureChannel(guild);
  } catch (e) {
    console.error(`✖ ${CHANNEL_NAME} 채널을 찾거나 만들지 못했어요:`, e.message);
  }
  if (config.mc.logPath) {
    if (!fs.existsSync(config.mc.logPath)) console.error(`⚠ 서버 로그 파일이 아직 없어요: ${config.mc.logPath} (서버가 켜지면 읽기 시작해요)`);
    new LogTail(config.mc.logPath, onLogLine).start();
  }
  if (canSend()) client.on(Events.MessageCreate, (m) => onDiscordMessage(m).catch((e) => console.error('디스코드→마크 실패:', e.message)));
  console.log(`✔ 마크 서버 연결: 로그 읽기 ${config.mc.logPath ? '켜짐' : '꺼짐'}, 명령 보내기 ${sendMode()}${channel ? `, 채널 #${channel.name}` : ''}`);
}
