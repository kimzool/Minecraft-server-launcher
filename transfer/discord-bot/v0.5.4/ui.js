// 사전예약 — 명령어·버튼·입력창
//   운영진: /사전예약 열기 · 현황 · 명단 · 마감 · 제외 · 다시올리기
//   누구나: 사전예약 글의 [🎟 사전예약하기] [🙋 내 예약 확인] 버튼
import {
  ActionRowBuilder, ButtonBuilder, ButtonStyle, ModalBuilder, TextInputBuilder, TextInputStyle,
  MessageFlags, EmbedBuilder, AttachmentBuilder, ChannelType, PermissionFlagsBits,
} from 'discord.js';
import { isStaff, findRole, findChannel } from '../guild.js';
import { state as decorState, overwritesFor } from '../decor/decorate.js';
import { save as storeSave } from '../store.js';
import { mcCommand, tellraw, onPlayerJoin, online, canSend, sendMode } from '../mc/bridge.js';
import { baseEmbed, cleanImageUrl, COLORS } from '../theme.js';
import { parseKst, fmt } from '../time.js';
import { audit } from '../audit.js';
import { newId } from '../store.js';
import * as P from './prereg.js';

const EPH = MessageFlags.Ephemeral;
const STAFF_ONLY = '🔒 이 명령어는 운영진만 쓸 수 있어요.';
const COLOR = 0xe6b450; // 금빛 — 사전예약
const CHANNEL_NAME = '🎟┃사전예약';

/** 🎟┃사전예약 채널 만들기 — 🧭 여행 안내소 안, 공지사항 바로 밑. 모두 보고 반응 가능, 글은 운영진·봇만.
 *  서버 꾸미기 기록에도 남겨서 /서버꾸미기 되돌리기 때 같이 정리돼요. */
export async function createPreregChannel(guild) {
  const st = decorState();
  const parentId = st.channels.cat_lobby && guild.channels.cache.get(st.channels.cat_lobby) ? st.channels.cat_lobby : null;
  const ch = await guild.channels.create({
    name: CHANNEL_NAME, type: ChannelType.GuildText, parent: parentId ?? undefined,
    topic: '사전예약 버튼을 누르고 마인크래프트 닉네임을 적으면 예약 완료! 목표 인원을 넘으면 모두에게 보상이 생겨요.',
    permissionOverwrites: overwritesFor('lobby', guild, st.roles || {}),
    reason: '사전예약 채널',
  });
  const notice = st.channels.notice && guild.channels.cache.get(st.channels.notice);
  if (notice && notice.parentId === ch.parentId) await ch.setPosition(notice.position + 1).catch(() => {});
  st.channels.prereg = ch.id;
  if (!st.created.channels.includes(ch.id)) st.created.channels.push(ch.id);
  storeSave('decor');
  return ch;
}

// 미리보기 중인 사전예약 글 (봇을 껐다 켜면 사라져요 → 다시 /사전예약 열기)
const setups = new Map();

// ─────────────────────────── 화면 만들기 ───────────────────────────
const unix = (iso) => Math.floor(new Date(iso).getTime() / 1000);

export function panelEmbed(s, c = s.campaign, by, now = Date.now()) {
  const n = P.count(s);
  const lines = [];
  if (c.body) lines.push(c.body, '');
  if (c.startAt && P.notStarted(c, now)) lines.push(`🟢 **사전예약 시작** · <t:${unix(c.startAt)}:F>`);
  if (c.closeAt && !c.closed) lines.push(`⏰ **사전예약 마감** · <t:${unix(c.closeAt)}:F> (<t:${unix(c.closeAt)}:R>)`);
  if (lines.length && lines[lines.length - 1] !== '') lines.push('');
  if (c.closed) {
    lines.push(`## 🔒 사전예약이 마감됐어요 · 최종 ${n.toLocaleString()}명`, '함께해 주셔서 고마워요! 오픈 소식은 공지사항에서 알려 드릴게요.');
  } else if (P.notStarted(c, now)) {
    lines.push(`## ⏳ 사전예약이 <t:${unix(c.startAt)}:R> 열려요`, '시간이 되면 아래 버튼이 열려요. 조금만 기다려 주세요!');
  } else {
    lines.push(`## 🎟 지금까지 ${n.toLocaleString()}명이 예약했어요`);
    lines.push('', '아래 **[🎟 사전예약하기]** 를 누르고 마인크래프트 닉네임을 적어 주세요.\n예약하면 **🎟 사전예약자** 역할을 받아요.');
  }
  const e = baseEmbed({ color: COLOR, title: `🎟 ${c.title}`, description: lines.join('\n'), authorName: by, image: c.image || undefined });
  if (c.rewards?.length) {
    e.addFields({ name: '🎁 사전예약 보상 (예약한 모두에게)', value: c.rewards.map((r) => `· ${r}`).join('\n').slice(0, 1024) });
  }
  return e;
}

export function panelButtons(c, now = Date.now()) {
  const waiting = P.notStarted(c, now);
  const label = c.closed ? '사전예약 마감' : waiting ? '곧 열려요' : '사전예약하기';
  return [new ActionRowBuilder().addComponents(
    new ButtonBuilder().setCustomId('pre:join').setLabel(label).setEmoji(waiting ? '⏳' : '🎟').setStyle(ButtonStyle.Success).setDisabled(!P.isOpen(c, now)),
    new ButtonBuilder().setCustomId('pre:me').setLabel('내 예약 확인').setEmoji('🙋').setStyle(ButtonStyle.Secondary),
  )];
}

function myStatus(s, userId) {
  const e = s.entries[userId];
  if (!e) return null;
  const c = s.campaign;
  const embed = new EmbedBuilder().setColor(COLOR).setTitle('🎟 내 사전예약')
    .setDescription([
      `**${e.no.toLocaleString()}번째** 여행자로 예약돼 있어요.`,
      `· 마인크래프트 닉네임: **${e.nick}**`,
      `· 예약한 때: ${fmt(new Date(e.at))}`,
      '',
      '닉네임이 틀렸다면 아래에서 바꿀 수 있어요. 보상은 이 닉네임으로 받아요.',
    ].join('\n'));
  const row = new ActionRowBuilder().addComponents(
    new ButtonBuilder().setCustomId('pre:nick').setLabel('닉네임 바꾸기').setEmoji('✏️').setStyle(ButtonStyle.Primary).setDisabled(!!c?.closed),
    new ButtonBuilder().setCustomId('pre:cancel').setLabel('예약 취소').setStyle(ButtonStyle.Danger).setDisabled(!!c?.closed),
  );
  return { embeds: [embed], components: [row] };
}

export function nickModal(current) {
  const t = new TextInputBuilder().setCustomId('nick').setLabel('마인크래프트 닉네임 (자바)').setStyle(TextInputStyle.Short)
    .setRequired(true).setMinLength(3).setMaxLength(16).setPlaceholder('예: Kimzool_01');
  if (current) t.setValue(current);
  return new ModalBuilder().setCustomId(current ? 'pm:nick' : 'pm:join').setTitle(current ? '✏️ 닉네임 바꾸기' : '🎟 사전예약하기')
    .addComponents(new ActionRowBuilder().addComponents(t));
}

export function setupModal(id, d = {}) {
  const row = (cid, label, style, { value, required = true, max, placeholder } = {}) => {
    const t = new TextInputBuilder().setCustomId(cid).setLabel(label).setStyle(style).setRequired(required);
    if (max) t.setMaxLength(max);
    if (placeholder) t.setPlaceholder(placeholder);
    if (value) t.setValue(String(value).slice(0, max || 4000));
    return new ActionRowBuilder().addComponents(t);
  };
  const S = TextInputStyle.Short, L = TextInputStyle.Paragraph;
  return new ModalBuilder().setCustomId(`pm:setup:${id}`).setTitle('🎟 사전예약 열기').addComponents(
    row('title', '제목', S, { value: d.title, max: 100, placeholder: '예: 김줄몬 정식 오픈 사전예약' }),
    row('body', '소개 (선택, 서버 오픈 일정 등)', L, { value: d.body, required: false, max: 2000, placeholder: '한울 지방을 여행할 첫 여행자를 모집해요!\n서버 오픈: 2027년 1월 1일 오후 8시' }),
    row('rewards', '사전예약 보상 (선택, 한 줄에 하나)', L, {
      value: d.rewardsText, required: false, max: 1500,
      placeholder: '몬스터볼 20개\n이상한사탕 3개\n사전예약 한정 칭호 "첫 여행자"',
    }),
    row('start', '사전예약 시작 시간 (비우면 바로, 한국 시간)', S, { value: d.startText, required: false, max: 30, placeholder: '예: 12-20 20:00' }),
    row('close', '사전예약 마감 시간 (선택, 한국 시간)', S, { value: d.closeText, required: false, max: 30, placeholder: '예: 12-31 23:59 (비우면 직접 마감)' }),
  );
}

function setupPreview(st, s) {
  const c = { ...st.c, closed: false };
  const fake = { campaign: c, entries: {}, nextNo: 1 };
  const notes = [];
  notes.push(...st.warn);
  if (st.editing) {
    const now = P.state();
    const cur = now.campaign;
    fake.entries = now.entries; // 지금 인원 그대로 보여 주기
    if (cur && P.notStarted(c) && !P.notStarted(cur)) notes.push('⚠ 이미 받는 중인데 시작 시간을 미래로 바꿔서, 그때까지 버튼이 다시 잠겨요.');
    return {
      content: `**수정 미리보기** · 예약 명단(${P.count(now)}명)과 보상 명령어는 그대로예요. **[저장]** 을 눌러야 사전예약 글이 바뀌어요.${notes.length ? `\n${notes.join('\n')}` : ''}\n(실제로 줄 아이템이 바뀌었다면 \`/사전예약 보상명령어\` 도 맞춰 주세요)`,
      embeds: [panelEmbed(fake, { ...c, closed: !!cur?.closed }, st.by)],
      components: [new ActionRowBuilder().addComponents(
        new ButtonBuilder().setCustomId(`pre:save:${st.id}`).setLabel('저장').setEmoji('💾').setStyle(ButtonStyle.Success),
        new ButtonBuilder().setCustomId(`pre:edit:${st.id}`).setLabel('다시 고치기').setStyle(ButtonStyle.Primary),
        new ButtonBuilder().setCustomId(`pre:drop:${st.id}`).setLabel('취소').setStyle(ButtonStyle.Secondary),
      )],
    };
  }
  if (c.startAt) notes.push(`⏳ 지금 글이 먼저 올라가고, 버튼은 **${fmt(new Date(c.startAt))}** 에 열려요. 그때 채널에 "사전예약 시작!" 안내도 올라가요.`);
  if (s.campaign && P.count(s)) notes.push(`📦 지난 사전예약 명단(${P.count(s)}명)은 data/prereg-history 폴더에 보관하고 새로 시작해요.`);
  return {
    content: `**미리보기** · ${st.channelId ? `<#${st.channelId}> 에 올라가요` : `**${CHANNEL_NAME}** 채널을 새로 만들어 올려요 (모두 볼 수 있고, 글은 운영진만 써요)`}. 아직 아무에게도 안 보여요.${notes.length ? `\n${notes.join('\n')}` : ''}`,
    embeds: [panelEmbed(fake, c, st.by)],
    components: [new ActionRowBuilder().addComponents(
      new ButtonBuilder().setCustomId(`pre:post:${st.id}`).setLabel('올리기').setEmoji('🎟').setStyle(ButtonStyle.Success),
      new ButtonBuilder().setCustomId(`pre:edit:${st.id}`).setLabel('수정').setStyle(ButtonStyle.Primary),
      new ButtonBuilder().setCustomId(`pre:drop:${st.id}`).setLabel('취소').setStyle(ButtonStyle.Secondary),
    )],
  };
}

// ─────────────────────────── 사전예약 글 고치기 ───────────────────────────
async function panelMessage(guild, s) {
  const c = s.campaign;
  if (!c?.channelId || !c.messageId) return null;
  const ch = await guild.channels.fetch(c.channelId).catch(() => null);
  return ch ? ch.messages.fetch(c.messageId).catch(() => null) : null;
}

let refreshTimer = null;
/** 사람이 몰려도 디스코드 제한에 안 걸리게 3초에 한 번만 고쳐요 */
export function refreshSoon(guild) {
  if (refreshTimer) return;
  refreshTimer = setTimeout(async () => {
    refreshTimer = null;
    await refreshNow(guild).catch((e) => console.error('사전예약 글 고치기 실패:', e.message));
  }, 3000);
}

async function refreshNow(guild) {
  const s = P.state();
  if (!s.campaign) return;
  const msg = await panelMessage(guild, s);
  if (msg) await msg.edit({ embeds: [panelEmbed(s, s.campaign, s.campaign.createdByName)], components: panelButtons(s.campaign) });
}

/** 시작 시간이 되면: 버튼 열기 + "사전예약 시작!" 안내 (한 번만) */
async function announceStart(guild) {
  const s = P.state();
  const c = s.campaign;
  if (!c || c.closed || c.startAnnounced || !P.isOpen(c)) return;
  c.startAnnounced = true;
  P.persist();
  await refreshNow(guild).catch(() => {});
  if (!c.startAt) return; // 바로 연 사전예약은 따로 알리지 않아요
  const ch = await guild.channels.fetch(c.channelId).catch(() => null);
  if (!ch) return;
  const msg = await panelMessage(guild, s);
  const e = baseEmbed({
    color: COLOR, title: '🎟 사전예약이 시작됐어요!',
    description: `**${c.title}** 사전예약 버튼이 열렸어요.\n${msg ? `[사전예약 글로 가기](${msg.url}) 에서 ` : ''}**[🎟 사전예약하기]** 를 누르고 마인크래프트 닉네임을 적어 주세요!`
      + (c.rewards?.length ? `\n\n🎁 **보상** · ${c.rewards.join(' · ')}`.slice(0, 1500) : ''),
  });
  await ch.send({ embeds: [e], allowedMentions: { parse: [] } }).catch((err) => console.error('사전예약 시작 안내 실패:', err.message));
  await audit(guild, { username: '자동' }, '사전예약 시작', c.title);
}

async function ensureRole(guild) {
  let role = findRole(guild, '사전예약자');
  if (role) return role;
  const me = guild.members.me;
  if (!me?.permissions.has(PermissionFlagsBits.ManageRoles)) return null;
  role = await guild.roles.create({ name: P.ROLE_NAME, color: COLOR, mentionable: false, reason: '사전예약 역할 자동 생성' }).catch(() => null);
  return role;
}

export async function closeCampaign(guild, user) {
  const s = P.state();
  if (!s.campaign || s.campaign.closed) return false;
  s.campaign.closed = true;
  s.campaign.closedAt = new Date().toISOString();
  P.persist();
  await refreshNow(guild).catch(() => {});
  const ch = await guild.channels.fetch(s.campaign.channelId).catch(() => null);
  if (ch) {
    const e = baseEmbed({ color: COLOR, title: '🔒 사전예약이 마감됐어요', description: `최종 **${P.count(s).toLocaleString()}명**이 함께해 주셨어요. 고마워요!\n오픈 소식은 공지사항에서 알려 드릴게요.` });
    await ch.send({ embeds: [e], allowedMentions: { parse: [] } }).catch(() => {});
  }
  await audit(guild, user ?? { username: '자동 마감' }, '사전예약 마감', `최종 ${P.count(s)}명`);
  return true;
}

/** 20초마다: 마감 시간이 지났으면 자동 마감 */
export async function preregTick(guild) {
  const c = P.state().campaign;
  if (c && !c.closed && !c.startAnnounced && P.isOpen(c)) await announceStart(guild);
  if (c && !c.closed && c.closeAt && new Date(c.closeAt).getTime() <= Date.now()) await closeCampaign(guild, null);
}

// ─────────────────────────── 보상 자동 지급 ───────────────────────────
const giving = new Set();
/** 명단에 있는 플레이어에게 보상 주기 (한 사람에 한 번) */
export async function deliverTo(guild, player) {
  const s = P.state();
  const c = s.campaign;
  if (!c?.deliver || !c.rewardCommands?.length || !canSend()) return false;
  const hit = P.findByNick(s, player);
  if (!hit) return false;
  const [uid, e] = hit;
  if (e.givenAt || giving.has(uid)) return false;
  giving.add(uid);
  try {
    await new Promise((r) => setTimeout(r, 3000)); // 접속 직후엔 몸이 아직 준비 중일 수 있어서 잠깐 기다려요
    for (const cmd of c.rewardCommands) {
      const reply = await mcCommand(P.fillCommand(cmd, player));
      if (reply && /No player was found|Unknown or incomplete command|Incorrect argument/i.test(reply)) throw new Error(`서버 답: ${reply.slice(0, 200)}`);
    }
    await tellraw(player, [{ text: '★ 사전예약 보상이 도착했어요! ', color: 'gold', bold: true }, { text: `${e.no}번째 여행자님, 함께해 주셔서 고마워요.`, color: 'yellow' }]).catch(() => {});
    e.givenAt = new Date().toISOString();
    P.persist();
    await audit(guild, { username: '자동 지급', id: uid }, '사전예약 보상 지급', `#${e.no} ${player}`);
    return true;
  } catch (err) {
    await audit(guild, { username: '자동 지급', id: uid }, '⚠ 사전예약 보상 지급 실패', `#${e.no} ${player}: ${err.message}`);
    return false;
  } finally {
    giving.delete(uid);
  }
}

let deliveryHooked = false;
export function setupDelivery(guild) {
  if (deliveryHooked) return;
  deliveryHooked = true;
  onPlayerJoin((name) => deliverTo(guild, name));
}

export function cmdsModal(cmds = []) {
  const t = new TextInputBuilder().setCustomId('cmds').setLabel('명령어 (한 줄에 하나, / 없이, {player} = 닉네임)').setStyle(TextInputStyle.Paragraph)
    .setRequired(false).setMaxLength(3000)
    .setPlaceholder('give {player} cobblemon:poke_ball 10\ncbvtitle give {player} prereg'); // 디스코드 제한: 100자 이하
  if (cmds.length) t.setValue(cmds.join('\n'));
  return new ModalBuilder().setCustomId('pm:cmds').setTitle('🎁 사전예약 보상 명령어').addComponents(new ActionRowBuilder().addComponents(t));
}

// ─────────────────────────── 명령어 ───────────────────────────
export async function onPreregCommand(interaction) {
  const sub = interaction.options.getSubcommand();
  if (!isStaff(interaction.member)) {
    await audit(interaction.guild, interaction.user, '막힘', `/사전예약 ${sub}`);
    return interaction.reply({ content: STAFF_ONLY, flags: EPH });
  }
  const s = P.state();
  const g = interaction.guild;

  if (sub === '열기') {
    if (s.campaign && !s.campaign.closed) {
      return interaction.reply({ content: `이미 진행 중인 사전예약이 있어요 (**${s.campaign.title}**, ${P.count(s)}명).\n새로 열려면 먼저 \`/사전예약 마감\` 을 해 주세요.`, flags: EPH });
    }
    const ch = interaction.options.getChannel('채널'); // 비우면 🎟┃사전예약 채널 (없으면 새로 만들어요)
    const img = cleanImageUrl(interaction.options.getString('이미지'));
    if (img === null) return interaction.reply({ content: '이미지 주소는 https:// 로 시작해야 해요.', flags: EPH });
    const id = newId();
    setups.set(id, { id, channelId: ch?.id ?? null, explicit: !!ch, image: img, by: interaction.member.displayName, byId: interaction.user.id, d: {} });
    return interaction.showModal(setupModal(id));
  }

  if (sub === '수정') {
    const c = s.campaign;
    if (!c) return interaction.reply({ content: '아직 연 사전예약이 없어요. `/사전예약 열기` 로 시작해요.', flags: EPH });
    const id = newId();
    const t = (iso) => (iso ? fmt(new Date(iso)) : '');
    const d = { title: c.title, body: c.body, rewardsText: (c.rewards || []).join('\n'), startText: t(c.startAt), closeText: t(c.closeAt) };
    const img = interaction.options.getString('이미지');
    const image = img === null ? c.image : cleanImageUrl(img);
    if (image === null) return interaction.reply({ content: '이미지 주소는 https:// 로 시작해야 해요.', flags: EPH });
    setups.set(id, { id, editing: true, orig: { startAt: c.startAt, closeAt: c.closeAt, startText: d.startText, closeText: d.closeText }, channelId: c.channelId, explicit: true, image, by: c.createdByName || interaction.member.displayName, byId: interaction.user.id, d });
    return interaction.showModal(setupModal(id, d));
  }

  if (sub === '현황') {
    if (!s.campaign) return interaction.reply({ content: '아직 연 사전예약이 없어요. `/사전예약 열기` 로 시작해요.', flags: EPH });
    const recent = Object.values(s.entries).sort((a, b) => b.no - a.no).slice(0, 10)
      .map((e) => `#${e.no} **${e.nick}** (${e.username}) · ${fmt(new Date(e.at))}`);
    const today = Object.values(s.entries).filter((e) => fmt(new Date(e.at)).slice(0, 10) === fmt(new Date()).slice(0, 10)).length;
    const e = new EmbedBuilder().setColor(COLOR).setTitle(`📊 사전예약 현황 · ${s.campaign.title}`)
      .setDescription([
        `상태: ${s.campaign.closed ? '🔒 마감' : P.notStarted(s.campaign) ? `⏳ 시작 전 (${fmt(new Date(s.campaign.startAt))} 시작)` : '🟢 받는 중'}`,
        `전체 **${P.count(s).toLocaleString()}명** · 오늘 ${today}명`,
        s.campaign.closeAt ? `마감 시간: ${fmt(new Date(s.campaign.closeAt))}` : null,
        `보상 자동 지급: ${s.campaign.deliver ? '🟢 켜짐' : '⚪ 꺼짐'} · 받은 사람 ${Object.values(s.entries).filter((x) => x.givenAt).length}명 · 명령어 ${s.campaign.rewardCommands?.length || 0}줄`,
        s.campaign.messageId ? `[사전예약 글 바로 가기](https://discord.com/channels/${g.id}/${s.campaign.channelId}/${s.campaign.messageId})` : null,
      ].filter(Boolean).join('\n'))
      .addFields({ name: '최근 예약 10명', value: recent.join('\n') || '아직 없어요' });
    if (s.campaign.rewards?.length) e.addFields({ name: '사전예약 보상', value: s.campaign.rewards.map((r) => `· ${r}`).join('\n').slice(0, 1024) });
    return interaction.reply({ embeds: [e], flags: EPH });
  }

  if (sub === '명단') {
    if (!P.count(s)) return interaction.reply({ content: '아직 예약한 사람이 없어요.', flags: EPH });
    const stamp = fmt(new Date()).replace(/[: ]/g, '-');
    await audit(g, interaction.user, '사전예약 명단 내려받음', `${P.count(s)}명`);
    return interaction.reply({
      content: `📋 사전예약 명단 **${P.count(s)}명**이에요.\n· \`.csv\` 는 엑셀로 열 수 있어요.\n· \`.txt\` 는 마크 닉네임만 한 줄씩이라, 게임 안 보상 지급에 바로 쓸 수 있어요.`,
      files: [
        new AttachmentBuilder(Buffer.from(P.toCsv(s), 'utf8'), { name: `사전예약_명단_${stamp}.csv` }),
        new AttachmentBuilder(Buffer.from(P.toNickList(s), 'utf8'), { name: `사전예약_닉네임_${stamp}.txt` }),
      ],
      flags: EPH,
    });
  }

  if (sub === '마감') {
    if (!s.campaign || s.campaign.closed) return interaction.reply({ content: '지금 받는 중인 사전예약이 없어요.', flags: EPH });
    return interaction.reply({
      content: `**${s.campaign.title}** 사전예약을 마감할까요? 지금 **${P.count(s)}명**이에요.\n마감하면 버튼이 잠기고, 채널에 마감 안내가 올라가요. 명단은 그대로 남아요.`,
      components: [new ActionRowBuilder().addComponents(
        new ButtonBuilder().setCustomId('pre:close').setLabel('마감하기').setEmoji('🔒').setStyle(ButtonStyle.Danger),
        new ButtonBuilder().setCustomId('pre:dismiss').setLabel('그만두기').setStyle(ButtonStyle.Secondary),
      )],
      flags: EPH,
    });
  }

  if (sub === '보상명령어') {
    if (!s.campaign) return interaction.reply({ content: '먼저 `/사전예약 열기` 로 사전예약을 열어 주세요.', flags: EPH });
    return interaction.showModal(cmdsModal(s.campaign.rewardCommands));
  }

  if (sub === '지급') {
    if (!s.campaign) return interaction.reply({ content: '먼저 `/사전예약 열기` 로 사전예약을 열어 주세요.', flags: EPH });
    const on = interaction.options.getString('상태', true) === 'on';
    if (on && !canSend()) return interaction.reply({ content: '✖ 봇이 마크 서버에 명령을 보낼 수 없어요. `.env` 의 `MC_CONSOLE_FILE` 또는 `RCON_PASSWORD` 를 채우고 봇을 다시 켜 주세요. (README 10번)', flags: EPH });
    if (on && !s.campaign.rewardCommands?.length) return interaction.reply({ content: '✖ 먼저 `/사전예약 보상명령어` 로 줄 명령어를 정해 주세요.', flags: EPH });
    s.campaign.deliver = on;
    P.persist();
    await audit(g, interaction.user, `사전예약 보상 자동 지급 ${on ? '켬' : '끔'}`, on ? s.campaign.rewardCommands.join('\n') : '');
    if (!on) return interaction.reply({ content: '⚪ 보상 자동 지급을 껐어요. 이미 받은 사람 기록은 그대로예요.', flags: EPH });
    // 지금 접속 중인 사람도 바로
    const now = [...online].filter((n) => P.findByNick(s, n));
    for (const n of now) deliverTo(g, n); // 마크 닉네임은 대소문자를 안 가려요
    const left = Object.values(s.entries).filter((x) => !x.givenAt).length;
    return interaction.reply({
      content: `🟢 **보상 자동 지급을 켰어요.** (보내는 방법: ${sendMode()})\n명단에 있는 사람이 마크 서버에 접속하면 3초 뒤 한 번만 보상을 받아요. 아직 안 받은 사람 ${left}명${now.length ? `, 지금 접속 중인 ${now.length}명은 바로 줘요` : ''}.\n주고 나면 봇-기록 채널에 남아요. ⚠ 서버 오픈 전 시험 서버에서는 켜지 마세요.`,
      flags: EPH,
    });
  }

  if (sub === '제외') {
    const user = interaction.options.getUser('대상', true);
    const e = P.unregister(s, user.id);
    if (!e) return interaction.reply({ content: `${user.username} 님은 사전예약 명단에 없어요.`, flags: EPH });
    P.persist();
    const role = findRole(g, '사전예약자');
    if (role) await g.members.fetch(user.id).then((m) => m.roles.remove(role, '사전예약 제외')).catch(() => {});
    refreshSoon(g);
    await audit(g, interaction.user, '사전예약 제외', `#${e.no} ${e.nick} (${user.username})`);
    return interaction.reply({ content: `🗑 ${user.username} 님(#${e.no} ${e.nick})을 명단에서 뺐어요.`, flags: EPH });
  }

  if (sub === '다시올리기') {
    if (!s.campaign) return interaction.reply({ content: '아직 연 사전예약이 없어요.', flags: EPH });
    const ch = interaction.options.getChannel('채널') || (await g.channels.fetch(s.campaign.channelId).catch(() => null)) || interaction.channel;
    await interaction.deferReply({ flags: EPH });
    const old = await panelMessage(g, s);
    const msg = await ch.send({ embeds: [panelEmbed(s, s.campaign, s.campaign.createdByName)], components: panelButtons(s.campaign), allowedMentions: { parse: [] } });
    if (old) await old.delete().catch(() => {});
    s.campaign.channelId = ch.id;
    s.campaign.messageId = msg.id;
    P.persist();
    await audit(g, interaction.user, '사전예약 글 다시 올림', '', msg.url);
    return interaction.editReply(`✅ 다시 올렸어요: ${msg.url}`);
  }
}

// ─────────────────────────── 버튼 ───────────────────────────
export async function onPreregButton(interaction) {
  const [, action, id] = interaction.customId.split(':');
  const g = interaction.guild;
  const s = P.state();

  // 누구나
  if (action === 'join') {
    if (!s.campaign || s.campaign.closed) return interaction.reply({ content: '🔒 사전예약이 마감됐어요.', flags: EPH });
    if (P.notStarted(s.campaign)) return interaction.reply({ content: `⏳ 사전예약은 <t:${unix(s.campaign.startAt)}:F> 에 열려요. 조금만 기다려 주세요!`, flags: EPH });
    const mine = myStatus(s, interaction.user.id);
    if (mine) return interaction.reply({ content: '🎟 이미 사전예약했어요!', ...mine, flags: EPH });
    return interaction.showModal(nickModal());
  }
  if (action === 'me') {
    const mine = myStatus(s, interaction.user.id);
    if (!mine) return interaction.reply({ content: s.campaign?.closed ? '이번 사전예약에 참여하지 않았어요.' : '아직 사전예약하지 않았어요. **[🎟 사전예약하기]** 를 눌러 주세요!', flags: EPH });
    return interaction.reply({ ...mine, flags: EPH });
  }
  if (action === 'nick') {
    if (s.campaign?.closed) return interaction.reply({ content: '🔒 마감 후에는 닉네임을 바꿀 수 없어요. 운영진에게 말해 주세요.', flags: EPH });
    return interaction.showModal(nickModal(s.entries[interaction.user.id]?.nick));
  }
  if (action === 'cancel') {
    return interaction.update({
      content: '정말 사전예약을 취소할까요? 다시 예약하면 번호가 새로 매겨져요.', embeds: [],
      components: [new ActionRowBuilder().addComponents(
        new ButtonBuilder().setCustomId('pre:cancelyes').setLabel('취소하기').setStyle(ButtonStyle.Danger),
        new ButtonBuilder().setCustomId('pre:dismiss').setLabel('그대로 두기').setStyle(ButtonStyle.Secondary),
      )],
    });
  }
  if (action === 'cancelyes') {
    if (s.campaign?.closed) return interaction.update({ content: '🔒 마감 후에는 취소할 수 없어요.', components: [] });
    const e = P.unregister(s, interaction.user.id);
    if (e) {
      P.persist();
      const role = findRole(g, '사전예약자');
      if (role) await interaction.member.roles.remove(role, '사전예약 취소').catch(() => {});
      refreshSoon(g);
      console.log(`🎟 사전예약 취소: #${e.no} ${e.nick} (${interaction.user.username})`);
    }
    return interaction.update({ content: '사전예약을 취소했어요. 언제든 다시 예약할 수 있어요.', embeds: [], components: [] });
  }
  if (action === 'dismiss') return interaction.update({ content: '알겠어요, 그대로 둘게요.', embeds: [], components: [] });

  // 운영진
  if (!isStaff(interaction.member)) return interaction.reply({ content: STAFF_ONLY, flags: EPH });

  if (action === 'close') {
    await interaction.update({ content: '⏳ 마감하는 중…', components: [] });
    const ok = await closeCampaign(g, interaction.user);
    return interaction.editReply(ok ? `🔒 마감했어요. 최종 ${P.count(P.state())}명. \`/사전예약 명단\` 으로 내려받을 수 있어요.` : '이미 마감돼 있어요.');
  }

  const st = setups.get(id);
  if (!st) return interaction.update({ content: '미리보기가 사라졌어요 (봇이 다시 켜졌을 수 있어요). `/사전예약 열기` 를 다시 해 주세요.', embeds: [], components: [] });
  if (action === 'drop') { setups.delete(id); return interaction.update({ content: '취소했어요. 아무것도 올라가지 않았어요.', embeds: [], components: [] }); }
  if (action === 'edit') return interaction.showModal(setupModal(id, st.d));
  if (action === 'save') {
    const c = s.campaign;
    if (!c || !st.editing) return interaction.update({ content: '고칠 사전예약이 없어요.', embeds: [], components: [] });
    const wasWaiting = P.notStarted(c);
    Object.assign(c, { title: st.c.title, body: st.c.body, image: st.c.image, rewards: st.c.rewards, startAt: st.c.startAt, closeAt: st.c.closeAt });
    if (P.notStarted(c)) c.startAnnounced = false;         // 시작 시간을 미래로 → 그때 "시작!" 안내
    else if (wasWaiting && !c.startAt) c.startAnnounced = false; // 시작 시간을 지웠으면 → 지금 바로 열고 안내
    P.persist();
    setups.delete(id);
    await interaction.update({ content: '⏳ 저장하는 중…', embeds: [], components: [] });
    await refreshNow(g).catch(() => {});
    await preregTick(g).catch(() => {});
    const msg = await panelMessage(g, s);
    await audit(g, interaction.user, '사전예약 글 수정', `${c.title}\n보상: ${c.rewards.join(' · ')}`, msg?.url);
    return interaction.editReply({ content: `💾 사전예약 글을 고쳤어요.${msg ? ` ${msg.url}` : ' (글을 못 찾았어요. `/사전예약 다시올리기` 를 해 주세요)'}\n예약 명단(${P.count(s)}명)은 그대로예요.` });
  }
  if (action === 'post') {
    if (s.campaign && !s.campaign.closed) return interaction.update({ content: '그새 다른 사전예약이 열렸어요. 먼저 마감해 주세요.', embeds: [], components: [] });
    await interaction.update({ content: '⏳ 올리는 중…', components: [] });
    let ch = st.channelId ? await g.channels.fetch(st.channelId).catch(() => null) : await findChannel(g, 'prereg').catch(() => null);
    if (!ch && !st.channelId) {
      try { ch = await createPreregChannel(g); } catch (e) {
        return interaction.editReply({ content: `✖ 사전예약 채널을 만들지 못했어요: ${e.message}\n봇에게 **채널 관리** 권한이 있는지 보거나, \`/사전예약 열기 채널:\` 로 올릴 채널을 골라 주세요.`, embeds: [] });
      }
    }
    if (!ch) return interaction.editReply({ content: '채널을 찾지 못했어요. 다시 `/사전예약 열기` 를 해 주세요.', embeds: [] });
    P.startCampaign(s, { ...st.c, id: st.id, channelId: ch.id, createdAt: new Date().toISOString(), createdBy: st.byId, createdByName: st.by });
    s.campaign.startAnnounced = !s.campaign.startAt; // 시간을 정했으면 그때 "시작!" 안내
    const msg = await ch.send({ embeds: [panelEmbed(s, s.campaign, st.by)], components: panelButtons(s.campaign), allowedMentions: { parse: [] } });
    s.campaign.messageId = msg.id;
    P.persist();
    setups.delete(id);
    await ensureRole(g);
    await audit(g, interaction.user, '사전예약 열림', s.campaign.title, msg.url);
    const when = s.campaign.startAt ? `\n⏳ 버튼은 ${fmt(new Date(s.campaign.startAt))} 에 저절로 열려요. (봇이 켜져 있어야 해요)` : '';
    return interaction.editReply({ content: `✅ 사전예약 글을 올렸어요: ${msg.url}${when}\n필요하면 \`/공지 올리기\` 로 알림과 함께 홍보해 보세요.`, embeds: [] });
  }
}

// ─────────────────────────── 입력창 ───────────────────────────
export async function onPreregModal(interaction) {
  const [, type, id] = interaction.customId.split(':');
  const g = interaction.guild;
  const v = (k) => { try { return interaction.fields.getTextInputValue(k).trim(); } catch { return ''; } };

  if (type === 'setup') {
    const st = setups.get(id);
    if (!st) return interaction.reply({ content: '미리보기가 사라졌어요. `/사전예약 열기` 를 다시 해 주세요.', flags: EPH });
    if (!st.channelId && !st.explicit) {
      const found = await findChannel(g, 'prereg').catch(() => null);
      st.channelId = found?.id ?? null;
    }
    st.d = { title: v('title'), body: v('body'), rewardsText: v('rewards'), startText: v('start'), closeText: v('close') };
    st.warn = [];
    const readTime = (text, what) => {
      if (!text) return null;
      // 수정할 때 원래 시간을 그대로 두었으면 (이미 지났어도) 그대로 써요
      if (st.editing && what === '시작 시간' && text === st.orig.startText) return st.orig.startAt;
      if (st.editing && what === '마감 시간' && text === st.orig.closeText) return st.orig.closeAt;
      const t = parseKst(text);
      if (!t) { st.warn.push(`⚠ ${what} "${text}" 을(를) 못 읽었어요. 예: 12-31 23:59 → 비운 것으로 봤어요.`); return null; }
      if (t.getTime() <= Date.now()) { st.warn.push(`⚠ ${what} ${fmt(t)} 은(는) 이미 지났어요 → 비운 것으로 봤어요.`); return null; }
      return t.toISOString();
    };
    const startAt = readTime(st.d.startText, '시작 시간');
    let closeAt = readTime(st.d.closeText, '마감 시간');
    if (startAt && closeAt && closeAt <= startAt) { st.warn.push('⚠ 마감 시간이 시작 시간보다 빨라서 마감 시간은 뺐어요.'); closeAt = null; }
    st.c = { title: st.d.title, body: st.d.body, image: st.image || '', rewards: P.parseRewards(st.d.rewardsText), startAt, closeAt };
    const view = setupPreview(st, P.state());
    if (interaction.isFromMessage()) return interaction.update(view);
    return interaction.reply({ ...view, flags: EPH });
  }

  if (type === 'cmds') {
    if (!isStaff(interaction.member)) return interaction.reply({ content: STAFF_ONLY, flags: EPH });
    const s = P.state();
    if (!s.campaign) return interaction.reply({ content: '사전예약이 없어요.', flags: EPH });
    s.campaign.rewardCommands = P.parseCommands(v('cmds'));
    P.persist();
    await audit(g, interaction.user, '사전예약 보상 명령어 바꿈', s.campaign.rewardCommands.join('\n') || '(비움)');
    const list = s.campaign.rewardCommands.map((c) => `\`${c}\``).join('\n') || '(없음)';
    return interaction.reply({
      content: `🎁 보상 명령어 ${s.campaign.rewardCommands.length}줄을 저장했어요.\n${list}\n\n예: 닉네임이 Kimzool 이면 \`${P.fillCommand(s.campaign.rewardCommands[0] || 'give {player} ...', 'Kimzool')}\` 로 보내요.\n오픈할 때 \`/사전예약 지급 상태:켜기\` 를 해 주세요.${s.campaign.deliver ? '\n(지급은 이미 켜져 있어요. 바뀐 명령어는 아직 안 받은 사람부터 적용돼요)' : ''}`.slice(0, 1990),
      flags: EPH,
    });
  }

  if (type === 'join' || type === 'nick') {
    const s = P.state();
    if (!s.campaign || s.campaign.closed) return interaction.reply({ content: '🔒 사전예약이 마감됐어요.', flags: EPH });
    if (P.notStarted(s.campaign)) return interaction.reply({ content: '⏳ 아직 사전예약 시작 전이에요.', flags: EPH });
    const chk = P.checkNick(v('nick'));
    if (!chk.ok) return interaction.reply({ content: `✖ ${chk.why}\n다시 **[🎟 사전예약하기]** 를 눌러 주세요.`, flags: EPH });
    if (P.nickOwner(s, chk.nick, interaction.user.id)) {
      return interaction.reply({ content: `✖ **${chk.nick}** 은(는) 이미 다른 분이 예약한 닉네임이에요. 내 닉네임이 맞다면 운영진에게 알려 주세요.`, flags: EPH });
    }
    const { entry, isNew } = P.register(s, interaction.user, chk.nick);
    P.persist();
    refreshSoon(g);

    if (!isNew) {
      console.log(`🎟 닉네임 변경: #${entry.no} ${entry.nick} (${interaction.user.username})`);
      if (type === 'nick' && interaction.isFromMessage()) return interaction.update({ content: `✏️ 닉네임을 **${entry.nick}** (으)로 바꿨어요.`, embeds: [], components: [] });
      return interaction.reply({ content: `✏️ 닉네임을 **${entry.nick}** (으)로 바꿨어요.`, flags: EPH });
    }

    console.log(`🎟 사전예약: #${entry.no} ${entry.nick} (${interaction.user.username})`);
    let roleNote = '';
    const role = await ensureRole(g);
    if (role) {
      await interaction.member.roles.add(role, '사전예약').catch(() => { roleNote = '\n(역할을 주지 못했어요. 운영진에게 알려 주세요. 예약은 정상이에요.)'; });
    }
    const c = s.campaign;
    return interaction.reply({
      content: [
        `🎉 **사전예약 완료!** ${entry.no.toLocaleString()}번째 여행자예요.`,
        `· 마인크래프트 닉네임: **${entry.nick}**`,
        role ? `· **${P.ROLE_NAME}** 역할을 받았어요.` : null,
        c.rewards?.length ? `\n🎁 오픈하면 보상을 받아요: ${c.rewards.join(' · ')}` : null,
      ].filter(Boolean).join('\n') + roleNote,
      flags: EPH,
    });
  }
}
