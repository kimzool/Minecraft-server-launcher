// 슬래시 명령어 목록 (봇이 켜질 때 서버에 자동 등록돼요)
import { SlashCommandBuilder, InteractionContextType, ChannelType } from 'discord.js';

const mentionOpt = (o) => o.setName('알림').setDescription('누구에게 알림을 보낼까요?')
  .addChoices(
    { name: '알림 없음', value: 'none' },
    { name: '🔔 알림 역할 받은 사람만', value: 'notify' },
    { name: '@everyone (서버장·관리자만)', value: 'everyone' },
  );
const target = (o, what = '글') => o.setName('대상').setDescription(`고르거나 이름을 쳐서 찾을 ${what}`).setRequired(true).setAutocomplete(true);

const guildOnly = (b) => b.setContexts(InteractionContextType.Guild);

export const commands = [
  guildOnly(new SlashCommandBuilder().setName('공지').setDescription('공지를 올리거나, 올린 소식을 고치고 내려요 (운영진)')
    .addSubcommand((s) => s.setName('올리기').setDescription('새 공지 쓰기 → 미리보기 → 올리기').addStringOption(mentionOpt))
    .addSubcommand((s) => s.setName('수정').setDescription('올린 공지·패치노트·이벤트·점검 글 고치기').addStringOption((o) => target(o)))
    .addSubcommand((s) => s.setName('삭제').setDescription('올린 공지·패치노트·이벤트·점검 글 내리기').addStringOption((o) => target(o)))),

  guildOnly(new SlashCommandBuilder().setName('패치노트').setDescription('업데이트 패치 내역')
    .addSubcommand((s) => s.setName('올리기').setDescription('패치노트 쓰기 (긴 글은 .txt 파일 첨부)')
      .addStringOption((o) => o.setName('버전').setDescription('예: v1.4.0 (파일을 첨부할 때는 꼭 적어 주세요)').setMaxLength(30))
      .addStringOption((o) => o.setName('제목').setDescription('예: 네온시티 오픈! (파일을 첨부할 때는 꼭 적어 주세요)').setMaxLength(100))
      .addAttachmentOption((o) => o.setName('파일').setDescription('항목이 많을 때 .txt 파일로 올리기'))
      .addStringOption(mentionOpt))
    .addSubcommand((s) => s.setName('목록').setDescription('지난 패치노트 모아 보기'))),

  guildOnly(new SlashCommandBuilder().setName('이벤트').setDescription('이벤트 소식 (운영진)')
    .addSubcommand((s) => s.setName('만들기').setDescription('이벤트 공지 + 디스코드 이벤트 일정 등록')
      .addStringOption(mentionOpt)
      .addStringOption((o) => o.setName('이미지').setDescription('배너 이미지 주소 (https, 선택)')))),

  guildOnly(new SlashCommandBuilder().setName('점검').setDescription('서버 점검 안내 (운영진)')
    .addSubcommand((s) => s.setName('시작').setDescription('점검 안내 올리기, 끝나는 시간에 자동으로 "점검 끝" 안내')
      .addStringOption((o) => o.setName('종료').setDescription('끝나는 시간 — 예: 15:00 또는 12-20 15:00').setRequired(true))
      .addStringOption((o) => o.setName('시작').setDescription('시작 시간 (비우면 지금)'))
      .addStringOption((o) => o.setName('이유').setDescription('점검 이유 (선택)').setMaxLength(300))
      .addStringOption(mentionOpt))
    .addSubcommand((s) => s.setName('종료').setDescription('예정보다 빨리 끝났을 때 바로 "점검 끝" 안내'))),

  guildOnly(new SlashCommandBuilder().setName('예약').setDescription('예약해 둔 소식 (운영진)')
    .addSubcommand((s) => s.setName('목록').setDescription('예약된 소식 보기'))
    .addSubcommand((s) => s.setName('취소').setDescription('예약 취소하기').addStringOption((o) => target(o, '예약')))),

  guildOnly(new SlashCommandBuilder().setName('서버꾸미기').setDescription('디스코드 서버를 김줄몬 여행 컨셉으로 꾸며요 (서버장)')
    .addSubcommand((s) => s.setName('미리보기').setDescription('바뀔 내용을 먼저 보여 주고, [적용]을 눌러야 바뀌어요'))
    .addSubcommand((s) => s.setName('되돌리기').setDescription('봇이 새로 만든 채널·역할만 지우고 원래대로'))
    .addSubcommand((s) => s.setName('모드').setDescription('개발 / 정식 출시 — 정식이면 역할 없는 사람은 규칙만 보여요')
      .addStringOption((o) => o.setName('상태').setDescription('바꿀 모드').setRequired(true)
        .addChoices({ name: '🛠 개발 (규칙·환영·공지·사전예약·자유수다만)', value: 'dev' }, { name: '🚀 정식 출시 (역할 없으면 규칙만)', value: 'launch' })))),
  guildOnly(new SlashCommandBuilder().setName('사전예약').setDescription('사전예약 받기 — 시작 시간·보상·버튼 등록·인원 집계 (운영진)')
    .addSubcommand((s) => s.setName('열기').setDescription('사전예약 글 쓰기 → 미리보기 → 올리기')
      .addChannelOption((o) => o.setName('채널').setDescription('올릴 채널 (비우면 지금 채널)').addChannelTypes(ChannelType.GuildText, ChannelType.GuildAnnouncement))
      .addStringOption((o) => o.setName('이미지').setDescription('배너 이미지 주소 (https, 선택)')))
    .addSubcommand((s) => s.setName('수정').setDescription('사전예약 글 고치기 — 제목·소개·보상·시작/마감 시간 (명단은 그대로)')
      .addStringOption((o) => o.setName('이미지').setDescription('배너 이미지를 바꿀 때만 (https)')))
    .addSubcommand((s) => s.setName('현황').setDescription('몇 명이 예약했는지, 최근 예약한 사람 보기'))
    .addSubcommand((s) => s.setName('명단').setDescription('예약 명단 내려받기 (엑셀 .csv + 닉네임 .txt)'))
    .addSubcommand((s) => s.setName('마감').setDescription('사전예약 마감하기 (버튼 잠금 + 마감 안내)'))
    .addSubcommand((s) => s.setName('보상명령어').setDescription('사전예약 보상을 줄 마크 명령어 정하기 ({player} 자리에 닉네임)'))
    .addSubcommand((s) => s.setName('지급').setDescription('명단에 있는 사람이 마크 서버에 접속하면 보상 자동 지급 켜기·끄기')
      .addStringOption((o) => o.setName('상태').setDescription('켜기 / 끄기').setRequired(true).addChoices({ name: '켜기', value: 'on' }, { name: '끄기', value: 'off' })))
    .addSubcommand((s) => s.setName('제외').setDescription('장난 예약 등을 명단에서 빼기')
      .addUserOption((o) => o.setName('대상').setDescription('뺄 사람').setRequired(true)))
    .addSubcommand((s) => s.setName('다시올리기').setDescription('사전예약 글을 지웠거나 옮길 때 다시 올리기')
      .addChannelOption((o) => o.setName('채널').setDescription('올릴 채널 (비우면 원래 채널)').addChannelTypes(ChannelType.GuildText, ChannelType.GuildAnnouncement)))),
].map((c) => c.toJSON());
