// 서버 모드 — 개발 / 정식 출시   (운영진·봇은 어느 모드든 전부 보여요)
//
//   🛠 개발:      운영진이 아닌 사람은 아래 다섯 채널만 보여요 (역할이 있어도 마찬가지)
//                 📜 규칙 · 👋 환영합니다 · 📢 공지사항 · 🎟 사전예약 · 💬 자유-수다
//                 자유-수다는 누구나 보고, 글은 규칙에 동의한 🎒 여행자부터 써요.
//   🚀 정식 출시: 역할 없는 사람(@everyone)은 📜 규칙만, 🎒 여행자는 전부 보여요.
import { ChannelType, OverwriteType, PermissionFlagsBits as P } from 'discord.js';
import { state, overwritesFor } from './decorate.js';
import { CATEGORIES, core } from './plan.js';
import * as store from '../store.js';
import { state as preregState } from '../prereg/prereg.js';

export const MODES = { dev: '🛠 개발', launch: '🚀 정식 출시' };
export const currentMode = () => state().mode || 'dev';

/** 개발 모드에서 보이는 채널 (plan.js 의 key) */
export const DEV_VISIBLE = ['rules', 'welcome', 'notice', 'prereg', 'chat'];

const MEMBER_CATS = CATEGORIES.filter((c) => c.access === 'member').map((c) => c.key);

const staffIds = (roleIds) => ['owner', 'admin', 'builder', 'dev'].map((k) => roleIds[k]).filter(Boolean);
const botOw = (guild) => ({ id: guild.members.me.id, type: OverwriteType.Member, allow: [P.ViewChannel, P.SendMessages, P.EmbedLinks, P.ReadMessageHistory, P.SendMessagesInThreads, P.ManageThreads] });

/** 운영진만 보이는 권한 (개발 모드에서 숨길 카테고리) */
function hiddenOw(guild, roleIds) {
  return [
    { id: guild.id, type: OverwriteType.Role, deny: [P.ViewChannel] },
    ...staffIds(roleIds).map((id) => ({ id, type: OverwriteType.Role, allow: [P.ViewChannel, P.SendMessages, P.Connect, P.Speak] })),
    botOw(guild),
  ];
}

/** 개발 모드의 자유-수다: 누구나 보고, 🎒 여행자·운영진이 써요 */
function devChatOw(guild, roleIds) {
  return [
    { id: guild.id, type: OverwriteType.Role, allow: [P.ViewChannel, P.ReadMessageHistory, P.AddReactions], deny: [P.SendMessages, P.SendMessagesInThreads, P.CreatePublicThreads] },
    ...[roleIds.traveler, ...staffIds(roleIds)].filter(Boolean).map((id) => ({ id, type: OverwriteType.Role, allow: [P.ViewChannel, P.SendMessages] })),
    botOw(guild),
  ];
}

/** 정식 출시 때 안내소 카테고리: @everyone 안 보임, 🎒 여행자·운영진·봇 보임 */
function launchLobbyOw(guild, roleIds) {
  const base = overwritesFor('lobby', guild, roleIds); // [everyone, ...staff, bot]
  return [
    { id: guild.id, type: OverwriteType.Role, deny: [P.ViewChannel, P.SendMessages, P.SendMessagesInThreads, P.CreatePublicThreads] },
    ...(roleIds.traveler ? [{ id: roleIds.traveler, type: OverwriteType.Role, allow: base[0].allow }] : []),
    ...base.slice(1).map((o) => (o.type === OverwriteType.Role ? { ...o, allow: [...o.allow, P.ViewChannel] } : o)),
  ];
}

/** 채널 찾기: 꾸미기 기록 → 없으면 이름(별칭)으로. 예) 사전예약 채널을 봇이 아닌 사람이 만들었을 때 */
function idsFor(all, st, key) {
  const ids = new Set();
  if (st.channels[key] && all.get(st.channels[key])) ids.add(st.channels[key]);
  const plan = CATEGORIES.flatMap((c) => c.channels).find((c) => c.key === key);
  // "✨ㅣ사전예약" 처럼 한글 ㅣ 를 구분선으로 쓴 이름도 알아봐요
  const norm = (x) => core(x).replace(/ㅣ/g, '');
  const names = plan ? [plan.name, ...plan.aliases].map(norm) : [];
  for (const ch of all.values()) {
    if (ch && ch.type !== ChannelType.GuildCategory && names.includes(norm(ch.name))) ids.add(ch.id);
  }
  // 사전예약 글이 올라가 있는 채널은 이름이 달라도 사전예약 채널이에요
  if (key === 'prereg') {
    const cid = preregState().campaign?.channelId;
    if (cid && all.get(cid)) ids.add(cid);
  }
  return [...ids];
}

/**
 * 모드별 계획: 카테고리마다 { cat, ow, keep: { 채널id: 따로 줄 권한 } }
 * keep 에 없는 채널은 카테고리 권한을 그대로 따라가요.
 */
function planFor(guild, mode, all) {
  const st = state();
  const r = st.roles;
  const lobby = overwritesFor('lobby', guild, r);
  const plan = [];
  if (mode === 'dev') {
    // 보일 채널은 어느 카테고리에 있든 따로 권한을 줘요
    const keep = {};
    for (const k of ['rules', 'welcome', 'notice', 'prereg']) for (const id of idsFor(all, st, k)) keep[id] = lobby;
    for (const id of idsFor(all, st, 'chat')) keep[id] = devChatOw(guild, r);
    plan.push({ cat: st.channels.cat_lobby, ow: hiddenOw(guild, r), keep });
    for (const k of MEMBER_CATS) plan.push({ cat: st.channels[k], ow: hiddenOw(guild, r), keep });
  } else {
    const keep = Object.fromEntries(idsFor(all, st, 'rules').map((id) => [id, lobby]));
    plan.push({ cat: st.channels.cat_lobby, ow: launchLobbyOw(guild, r), keep });
    for (const k of MEMBER_CATS) plan.push({ cat: st.channels[k], ow: overwritesFor('member', guild, r), keep: {} });
  }
  return plan.filter((p) => p.cat);
}

/** 무엇이 바뀌는지 (미리보기) */
export async function describeMode(guild, mode) {
  const st = state();
  const problems = [];
  const all = await guild.channels.fetch();
  if (!st.channels.cat_lobby || !all.get(st.channels.cat_lobby)) problems.push('🧭 여행 안내소 카테고리를 찾지 못했어요. 먼저 `/서버꾸미기 미리보기` → [적용] 을 해 주세요.');
  if (!st.roles.traveler || !guild.roles.cache.get(st.roles.traveler)) problems.push('규칙 동의로 받는 역할을 찾지 못했어요. 먼저 서버 꾸미기를 적용해 주세요.');
  const visible = [], hidden = [];
  for (const p of planFor(guild, mode, all)) {
    for (const ch of all.values()) {
      if (!ch || ch.parentId !== p.cat) continue;
      (p.keep[ch.id] ? visible : hidden).push(ch.name);
    }
  }
  // 카테고리 밖에 있는 채널은 손대지 않아요 → 누구나 보이는 게 있으면 알려 줘요
  const loose = [...all.values()].filter((c) => c && !c.parentId && c.type !== ChannelType.GuildCategory && c.permissionsFor(guild.roles.everyone)?.has(P.ViewChannel)).map((c) => c.name);
  return { problems, visible, hidden, loose, traveler: guild.roles.cache.get(st.roles.traveler)?.name, mode };
}

/** 모드 바꾸기 */
export async function setMode(guild, mode) {
  const st = state();
  const all = await guild.channels.fetch();
  const log = [];
  for (const p of planFor(guild, mode, all)) {
    const cat = all.get(p.cat);
    if (!cat) continue;
    await cat.permissionOverwrites.set(p.ow, `서버 모드: ${MODES[mode]}`);
    log.push(`📁 ${cat.name}`);
    for (const ch of all.values()) {
      if (!ch || ch.parentId !== cat.id) continue;
      try {
        if (p.keep[ch.id]) { await ch.permissionOverwrites.set(p.keep[ch.id], `서버 모드: ${MODES[mode]}`); log.push(`  👀 ${ch.name}`); }
        else await ch.lockPermissions();
      } catch (e) { log.push(`  ⚠ ${ch.name}: ${e.message}`); }
    }
  }
  st.mode = mode;
  st.modeChangedAt = new Date().toISOString();
  store.save('decor');
  return log;
}

/** 서버 꾸미기를 다시 적용한 뒤에도 고른 모드를 유지 */
export async function reapplyMode(guild) {
  return state().mode ? setMode(guild, state().mode) : [];
}
