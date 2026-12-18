// ════════════════════════════════════════════
// 김줄몬 안내원 — 디스코드 봇 (2~3단계: 소식 올리기 + 서버 꾸미기 + 사전예약)
// 실행: 시작.bat 더블클릭, 또는  npm start
// ════════════════════════════════════════════
import { Client, Events, GatewayIntentBits, REST, Routes, MessageFlags, ActivityType } from 'discord.js';
import { config, checkConfig } from './config.js';
import { commands } from './commands.js';
import { onCommand, onButton, onModal, onAutocomplete } from './features/ui.js';
import { publish, endMaint } from './features/publish.js';
import { audit } from './audit.js';
import { onDecorateCommand, onDecorateButton, onRulesAgree, onRoleToggle } from './decor/ui.js';
import * as store from './store.js';
import { onPreregCommand, onPreregButton, onPreregModal, preregTick, setupDelivery } from './prereg/ui.js';
import { startBridge, enabled as mcEnabled } from './mc/bridge.js';
import { reapplyMode, currentMode, MODES } from './decor/mode.js';

checkConfig();

const client = new Client({
  // 마크 채팅 연동을 켰을 때만 메시지 읽기 권한을 써요 (개발자 포털에서 MESSAGE CONTENT INTENT 켜기 필요)
  intents: [GatewayIntentBits.Guilds, ...(mcEnabled() ? [GatewayIntentBits.GuildMessages, GatewayIntentBits.MessageContent] : [])],
  // 봇이 보내는 모든 메시지는 기본적으로 아무도 부르지 않아요 (필요할 때만 따로 허용)
  allowedMentions: { parse: [] },
});

async function registerCommands() {
  const rest = new REST().setToken(config.token);
  await rest.put(Routes.applicationGuildCommands(config.clientId, config.guildId), { body: commands });
  console.log(`✔ 슬래시 명령어 ${commands.length}개를 서버에 등록했어요.`);
}

// ── 예약 글 올리기 + 점검 끝 자동 안내 (20초마다 확인) ──
let ticking = false;
async function tick() {
  if (ticking) return;
  ticking = true;
  try {
    const guild = await client.guilds.fetch(config.guildId);
    const now = Date.now();

    const sch = store.schedule();
    const due = sch.filter((s) => new Date(s.at).getTime() <= now);
    for (const s of due) {
      sch.splice(sch.indexOf(s), 1);
      store.save('schedule');
      const draft = store.drafts()[s.draftId];
      if (!draft) continue;
      try {
        const r = await publish(guild, draft);
        console.log(`⏰ 예약 글을 올렸어요: ${r.url}`);
        if (r.warnings.length) await audit(guild, { id: draft.authorId, username: draft.authorName }, '예약 글 참고', r.warnings.join('\n'));
      } catch (e) {
        console.error('예약 글 올리기 실패:', e);
        await audit(guild, { id: draft.authorId, username: draft.authorName }, '⚠ 예약 글을 올리지 못했어요', e.message);
      }
    }

    for (const [postId, m] of Object.entries(store.maint())) {
      if (new Date(m.endAt).getTime() <= now) await endMaint(guild, postId, null, false).catch((e) => console.error('점검 끝 안내 실패:', e));
    }

    await preregTick(guild).catch((e) => console.error('사전예약 자동 마감 실패:', e));
  } catch (e) {
    console.error('예약 확인 중 문제:', e.message);
  } finally {
    ticking = false;
  }
}

client.once(Events.ClientReady, async (c) => {
  console.log(`✔ ${c.user.tag} 로 접속했어요.`);
  const guild = await c.guilds.fetch(config.guildId).catch(() => null);
  if (!guild) {
    console.error('✖ GUILD_ID 서버에 봇이 들어가 있지 않아요. 사용 설명서의 "봇 초대하기"를 해 주세요.');
    process.exit(1);
  }
  try { await registerCommands(); } catch (e) { console.error('✖ 명령어 등록 실패:', e.message); }
  c.user.setActivity(`${config.mcName} 여행 안내`, { type: ActivityType.Playing });
  store.cleanupDrafts();
  await startBridge(c, guild).catch((e) => console.error('✖ 마크 서버 연결 실패:', e.message));
  setupDelivery(guild);
  // 고른 서버 모드(개발/정식)가 있으면 권한을 다시 맞춰요 (봇을 고친 뒤에도 바로 반영되게)
  try {
    const log = await reapplyMode(guild);
    if (log.length) console.log(`✔ 서버 모드 ${MODES[currentMode()]} 권한 맞춤:\n${log.join('\n')}`);
  } catch (e) { console.error('서버 모드 맞추기 실패:', e.message); }
  setInterval(tick, 20e3);
  tick();
  console.log('✔ 준비 끝! 디스코드에서 /공지 올리기 를 써 보세요. (끄려면 이 창을 닫거나 Ctrl+C)');
});

client.on(Events.InteractionCreate, async (interaction) => {
  // 다른 서버에서 온 요청은 무시
  if (!interaction.inGuild() || interaction.guildId !== config.guildId) return;
  try {
    if (interaction.isAutocomplete()) return await onAutocomplete(interaction);
    if (interaction.isChatInputCommand()) {
      if (interaction.commandName === '서버꾸미기') return await onDecorateCommand(interaction);
      if (interaction.commandName === '사전예약') return await onPreregCommand(interaction);
      return await onCommand(interaction);
    }
    if (interaction.isButton()) {
      const id = interaction.customId;
      if (id === 'rules:agree') return await onRulesAgree(interaction);       // 누구나
      if (id.startsWith('role:toggle:')) return await onRoleToggle(interaction); // 누구나
      if (id.startsWith('pre:')) return await onPreregButton(interaction);      // 누구나 + 운영진(안에서 확인)
      if (id.startsWith('deco:')) return await onDecorateButton(interaction);  // 서버장
      return await onButton(interaction);                                     // 운영진
    }
    if (interaction.isModalSubmit()) {
      if (interaction.customId.startsWith('pm:')) return await onPreregModal(interaction);
      return await onModal(interaction);
    }
  } catch (e) {
    console.error('처리 중 문제:', e);
    if (interaction.isAutocomplete()) return;
    const msg = { content: `✖ 문제가 생겼어요: ${e.message}`, flags: MessageFlags.Ephemeral };
    if (interaction.deferred || interaction.replied) await interaction.followUp(msg).catch(() => {});
    else await interaction.reply(msg).catch(() => {});
  }
});

client.on(Events.Error, (e) => console.error('디스코드 연결 문제:', e.message));
process.on('unhandledRejection', (e) => console.error('처리되지 않은 문제:', e));

client.login(config.token).catch((e) => {
  if (/disallowed intents/i.test(e.message)) {
    console.error('✖ 마크 채팅 연동에 필요한 권한이 꺼져 있어요. 개발자 포털 → Bot → MESSAGE CONTENT INTENT 를 켜고 [Save Changes] 후 다시 켜 주세요.\n  (연동을 안 쓰려면 .env 의 MC_LOG_PATH, MC_CONSOLE_FILE, RCON_PASSWORD 를 비워요)');
    process.exit(1);
  }
  console.error('✖ 로그인 실패. .env 의 DISCORD_TOKEN 이 맞는지 확인해 주세요.', e.message);
  process.exit(1);
});
