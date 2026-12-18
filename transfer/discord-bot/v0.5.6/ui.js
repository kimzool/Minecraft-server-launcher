// /서버꾸미기 명령어와 규칙 동의·알림 역할 버튼
import { ActionRowBuilder, ButtonBuilder, ButtonStyle, EmbedBuilder, MessageFlags, PermissionFlagsBits } from 'discord.js';
import { analyze, describe, apply, describeRevert, revert, state } from './decorate.js';
import { MODES, currentMode, describeMode, setMode, reapplyMode } from './mode.js';
import { ROLES, core } from './plan.js';
import { COLORS } from '../theme.js';
import { audit } from '../audit.js';

const EPH = MessageFlags.Ephemeral;
let busy = false; // 동시에 두 번 돌지 않게

/** 서버 꾸미기는 서버 주인 · 관리자 권한 · 서버장 역할만 */
export function canDecorate(member) {
  if (!member) return false;
  if (member.guild.ownerId === member.id) return true;
  if (member.permissions.has(PermissionFlagsBits.Administrator)) return true;
  return member.roles.cache.some((r) => core(r.name).includes('서버장'));
}

const list = (arr, empty = '없음') => {
  if (!arr.length) return empty;
  let s = '';
  for (let i = 0; i < arr.length; i++) {
    const line = `· ${arr[i]}\n`;
    if (s.length + line.length > 1000) { s += `…외 ${arr.length - i}개`; break; }
    s += line;
  }
  return s;
};

export async function onDecorateCommand(interaction) {
  if (!canDecorate(interaction.member)) return interaction.reply({ content: '🔒 서버 꾸미기는 서버장만 쓸 수 있어요.', flags: EPH });
  const sub = interaction.options.getSubcommand();
  await interaction.deferReply({ flags: EPH });

  if (sub === '미리보기') {
    const d = describe(await analyze(interaction.guild));
    const e = new EmbedBuilder().setColor(COLORS.notice).setTitle('🧭 서버 꾸미기 미리보기')
      .setDescription('아직 아무것도 바뀌지 않았어요. **[적용]** 을 눌러야 바뀌어요.\n**기존 채널·역할·메시지는 하나도 지우지 않아요.**')
      .addFields(
        { name: `✨ 새로 만들 것 (${d.create.length})`, value: list(d.create) },
        { name: `✏️ 이름을 맞추거나 옮길 것 (${d.rename.length})`, value: list(d.rename) },
        { name: `✅ 그대로 둘 것 (${d.keep.length})`, value: list(d.keep) },
        { name: `🗂 계획에 없는 것 — 지우지 않아요, 필요 없으면 직접 정리하세요 (${d.leftovers.length})`, value: list(d.leftovers) },
        ...(d.problems.length ? [{ name: '⚠ 확인할 것', value: list(d.problems) }] : []),
      )
      .setFooter({ text: '적용 전에 지금 구조를 파일로 백업해요 · 나중에 /서버꾸미기 되돌리기 로 새로 만든 것만 지울 수 있어요' });
    const blocked = d.problems.some((p) => p.startsWith('봇에게'));
    const row = new ActionRowBuilder().addComponents(
      new ButtonBuilder().setCustomId('deco:apply').setLabel('적용').setEmoji('🧭').setStyle(ButtonStyle.Success).setDisabled(blocked),
      new ButtonBuilder().setCustomId('deco:cancel').setLabel('취소').setStyle(ButtonStyle.Secondary),
    );
    return interaction.editReply({ embeds: [e], components: [row] });
  }

  if (sub === '모드') {
    const mode = interaction.options.getString('상태', true);
    const d = await describeMode(interaction.guild, mode);
    if (d.problems.length) return interaction.editReply(`✖ ${d.problems.join('\n')}`);
    const now = currentMode();
    const e = new EmbedBuilder().setColor(mode === 'launch' ? COLORS.event : COLORS.notice)
      .setTitle(`${MODES[mode]} 모드로 바꿀까요?`)
      .setDescription(`지금 모드: **${MODES[now]}**${now === mode ? ' (같은 모드예요. 권한을 다시 맞추기만 해요)' : ''}\n아직 아무것도 바뀌지 않았어요. **[바꾸기]** 를 눌러야 바뀌어요. 언제든 다시 바꿀 수 있어요.`)
      .addFields(mode === 'launch'
        ? [
          { name: '👀 역할 없는 사람(@everyone)', value: `**${d.visible[0] ?? '📜 규칙'}** 만 보여요` },
          { name: `✅ ${d.traveler} 역할이 있으면`, value: '모든 채널이 보여요. 규칙의 [동의] 버튼을 누르면 바로 받아요.' },
        ]
        : [
          { name: '👀 운영진이 아닌 사람 (역할이 있어도)', value: `${list(d.visible)}\n자유-수다는 누구나 보고, 글은 ${d.traveler} 부터 써요.` },
          { name: `🙈 운영진만 보이게 될 채널 (${d.hidden.length})`, value: list(d.hidden) },
        ])
      .setFooter({ text: '운영진·봇은 어느 모드든 전부 보여요 · 🔒 운영진 카테고리는 그대로예요' });
    if (d.loose.length) e.addFields({ name: '⚠ 카테고리 밖에 있어서 누구나 보이는 채널 (모드가 손대지 않아요)', value: list(d.loose) });
    const row = new ActionRowBuilder().addComponents(
      new ButtonBuilder().setCustomId(`deco:mode:${mode}`).setLabel('바꾸기').setEmoji(mode === 'launch' ? '🚀' : '🛠').setStyle(ButtonStyle.Success),
      new ButtonBuilder().setCustomId('deco:cancel').setLabel('취소').setStyle(ButtonStyle.Secondary),
    );
    return interaction.editReply({ embeds: [e], components: [row] });
  }

  if (sub === '되돌리기') {
    const r = await describeRevert(interaction.guild);
    if (!r.remove.length && !r.restore.length) return interaction.editReply('되돌릴 것이 없어요. (봇이 새로 만든 채널·역할이 없어요)');
    const e = new EmbedBuilder().setColor(COLORS.maint).setTitle('↩ 서버 꾸미기 되돌리기')
      .setDescription('봇이 **새로 만든 것만** 지우고, 이름을 맞췄던 기존 채널·역할은 원래 이름·위치·권한으로 돌려놓아요.\n⚠ 새로 만든 채널 안에 쌓인 대화도 함께 사라져요.')
      .addFields(
        { name: `🗑 지울 것 (${r.remove.length})`, value: list(r.remove) },
        { name: `↩ 원래대로 돌릴 것 (${r.restore.length})`, value: list(r.restore) },
      );
    const row = new ActionRowBuilder().addComponents(
      new ButtonBuilder().setCustomId('deco:revert').setLabel('되돌리기').setStyle(ButtonStyle.Danger),
      new ButtonBuilder().setCustomId('deco:cancel').setLabel('취소').setStyle(ButtonStyle.Secondary),
    );
    return interaction.editReply({ embeds: [e], components: [row] });
  }
}

export async function onDecorateButton(interaction) {
  if (!canDecorate(interaction.member)) return interaction.reply({ content: '🔒 서버장만 누를 수 있어요.', flags: EPH });
  const action = interaction.customId.split(':')[1];
  if (action === 'cancel') return interaction.update({ content: '취소했어요. 아무것도 바뀌지 않았어요.', embeds: [], components: [] });
  if (busy) return interaction.reply({ content: '이미 꾸미는 중이에요. 잠시만 기다려 주세요.', flags: EPH });
  busy = true;
  try {
    await interaction.update({ content: '⏳ 시작했어요…', embeds: [], components: [] });
    const progress = (t) => interaction.editReply({ content: t }).catch(() => {});
    if (action === 'mode') {
      const mode = interaction.customId.split(':')[2];
      const log = await setMode(interaction.guild, mode);
      await audit(interaction.guild, interaction.user, `서버 모드: ${MODES[mode]}`, log.join('\n'));
      return interaction.editReply({ content: `✅ **${MODES[mode]}** 모드로 바꿨어요.\n${list(log)}`.slice(0, 1990) });
    }
    if (action === 'apply') {
      const { log, backup } = await apply(interaction.guild, progress);
      for (const l of await reapplyMode(interaction.guild).catch((e) => [`⚠ 정식 출시 모드 다시 맞추기 실패: ${e.message}`])) log.push(l);
      await audit(interaction.guild, interaction.user, '서버 꾸미기 적용', `백업: ${backup}\n${log.join('\n')}`);
      return interaction.editReply({ content: `✅ 꾸미기 끝! (백업: \`data/backups/${backup}\`)\n${list(log, '바뀐 것 없음 (이미 꾸며져 있어요)')}`.slice(0, 1990) });
    }
    if (action === 'revert') {
      const log = await revert(interaction.guild);
      await audit(interaction.guild, interaction.user, '서버 꾸미기 되돌림', log.join('\n'));
      return interaction.editReply({ content: `↩ 되돌렸어요.\n${list(log)}`.slice(0, 1990) });
    }
  } catch (e) {
    console.error(e);
    return interaction.editReply({ content: `✖ 중간에 멈췄어요: ${e.message}\n다시 /서버꾸미기 미리보기 를 실행하면 남은 것만 이어서 해요.` });
  } finally {
    busy = false;
  }
}

function roleFor(guild, key) {
  const id = state().roles[key];
  const plan = ROLES.find((r) => r.key === key);
  return (id && guild.roles.cache.get(id)) || guild.roles.cache.find((r) => [plan.name, ...plan.aliases].map(core).includes(core(r.name))) || null;
}

/** 📜 규칙 동의 → 🎒 여행자 */
export async function onRulesAgree(interaction) {
  const role = roleFor(interaction.guild, 'traveler');
  if (!role) return interaction.reply({ content: '여행자 역할을 찾지 못했어요. 운영진에게 알려 주세요.', flags: EPH });
  if (interaction.member.roles.cache.has(role.id)) return interaction.reply({ content: '🎒 이미 여행자예요! 좋은 여행 되세요.', flags: EPH });
  await interaction.member.roles.add(role, '규칙 동의');
  const ch = state().channels;
  return interaction.reply({
    content: `🎒 **여행자가 되었어요!** ${state().mode === 'dev' ? '지금은 정식 오픈 준비 중이라 💬 자유-수다에 글을 쓸 수 있어요. 오픈하면 모든 채널이 열려요!' : '이제 모든 채널이 열렸어요.'}\n${ch.welcome ? `<#${ch.welcome}> 에서 시작 방법을 보고, ` : ''}${ch.notify ? `<#${ch.notify}> 에서 받고 싶은 알림을 골라 보세요.` : ''}`,
    flags: EPH,
  });
}

/** 🔔 알림 역할 켜고 끄기 */
export async function onRoleToggle(interaction) {
  const key = interaction.customId.split(':')[2];
  const plan = ROLES.find((r) => r.key === key && r.notify);
  if (!plan) return interaction.reply({ content: '모르는 알림이에요.', flags: EPH });
  const role = roleFor(interaction.guild, key);
  if (!role) return interaction.reply({ content: '알림 역할을 찾지 못했어요. 운영진에게 알려 주세요.', flags: EPH });
  if (interaction.member.roles.cache.has(role.id)) {
    await interaction.member.roles.remove(role, '알림 끄기');
    return interaction.reply({ content: `🔕 **${plan.label}** 을(를) 껐어요.`, flags: EPH });
  }
  await interaction.member.roles.add(role, '알림 켜기');
  return interaction.reply({ content: `${plan.emoji} **${plan.label}** 을(를) 켰어요!`, flags: EPH });
}
