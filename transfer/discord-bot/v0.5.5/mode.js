// 서버 모드 — 개발 / 정식 출시
//   개발(지금):   🧭 여행 안내소는 누구나 보임 (규칙·공지·사전예약 …)
//   정식 출시:    역할 없는 사람(@everyone)은 📜 규칙만 보이고, 규칙에 동의해 역할을 받으면 전부 보여요.
import { ChannelType, OverwriteType, PermissionFlagsBits as P } from 'discord.js';
import { state, overwritesFor } from './decorate.js';
import * as store from '../store.js';

export const MODES = { dev: '🛠 개발', launch: '🚀 정식 출시' };
export const currentMode = () => state().mode || 'dev';

/** 정식 출시 때 안내소 카테고리 권한: @everyone 안 보임, 역할 있는 사람·운영진·봇 보임 */
function launchOverwrites(guild, roleIds) {
  const base = overwritesFor('lobby', guild, roleIds); // [everyone, ...staff, bot]
  const everyone = base[0];
  return [
    { id: guild.id, type: OverwriteType.Role, deny: [P.ViewChannel, P.SendMessages, P.SendMessagesInThreads, P.CreatePublicThreads] },
    ...(roleIds.traveler ? [{ id: roleIds.traveler, type: OverwriteType.Role, allow: everyone.allow }] : []),
    ...base.slice(1).map((o) => (o.type === OverwriteType.Role ? { ...o, allow: [...o.allow, P.ViewChannel] } : o)),
  ];
}

/** 무엇이 바뀌는지 (미리보기) */
export async function describeMode(guild, mode) {
  const st = state();
  const problems = [];
  const cat = st.channels.cat_lobby && await guild.channels.fetch(st.channels.cat_lobby).catch(() => null);
  if (!cat) problems.push('🧭 여행 안내소 카테고리를 찾지 못했어요. 먼저 `/서버꾸미기 미리보기` → [적용] 을 해 주세요.');
  if (!st.roles.traveler || !guild.roles.cache.get(st.roles.traveler)) problems.push('규칙 동의로 받는 역할을 찾지 못했어요. 먼저 서버 꾸미기를 적용해 주세요.');
  const all = await guild.channels.fetch();
  const inLobby = cat ? [...all.values()].filter((c) => c && c.parentId === cat.id) : [];
  const rules = inLobby.find((c) => c.id === st.channels.rules);
  const hidden = inLobby.filter((c) => c.id !== st.channels.rules).map((c) => c.name);
  // 카테고리 밖에 있는 채널은 모드가 손대지 않아요 → 누구나 보이는 게 있으면 알려 줘요
  const loose = [...all.values()].filter((c) => c && !c.parentId && c.type !== ChannelType.GuildCategory && c.permissionsFor(guild.roles.everyone)?.has(P.ViewChannel)).map((c) => c.name);
  return { problems, rules: rules?.name, hidden, loose, traveler: guild.roles.cache.get(st.roles.traveler)?.name, mode };
}

/** 모드 바꾸기 */
export async function setMode(guild, mode) {
  const st = state();
  const roleIds = st.roles;
  const cat = await guild.channels.fetch(st.channels.cat_lobby);
  const all = await guild.channels.fetch();
  const lobbyOw = overwritesFor('lobby', guild, roleIds);
  const log = [];

  if (mode === 'launch') {
    await cat.permissionOverwrites.set(launchOverwrites(guild, roleIds), '정식 출시 모드');
    log.push(`📁 ${cat.name}: 역할 없는 사람은 안 보이게`);
  } else {
    await cat.permissionOverwrites.set(lobbyOw, '개발 모드');
    log.push(`📁 ${cat.name}: 누구나 보이게`);
  }
  for (const ch of all.values()) {
    if (!ch || ch.parentId !== cat.id) continue;
    if (ch.id === st.channels.rules) {
      // 규칙은 언제나 누구나 보이게 (정식 모드에선 카테고리와 따로)
      if (mode === 'launch') { await ch.permissionOverwrites.set(lobbyOw, '정식 출시 모드: 규칙은 누구나'); log.push(`# ${ch.name}: 누구나 보임 (그대로)`); }
      else await ch.lockPermissions().catch(() => {});
      continue;
    }
    await ch.lockPermissions().catch((e) => log.push(`⚠ ${ch.name}: ${e.message}`));
  }
  if (mode === 'launch') log.push(`그 밖의 안내소 채널은 역할이 있어야 보여요`);
  st.mode = mode;
  st.modeChangedAt = new Date().toISOString();
  store.save('decor');
  return log;
}

/** 서버 꾸미기를 다시 적용한 뒤에도 정식 모드를 유지 */
export async function reapplyMode(guild) {
  if (currentMode() === 'launch') return setMode(guild, 'launch');
  return [];
}
