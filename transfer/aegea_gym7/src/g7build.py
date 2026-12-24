# ---------------------------------------------------------------- 체육관 6 트레이너·짓기 (egpack.py 안에서 exec)
exec(open('/tmp/eg/g7teams.py').read())
DLG7 = lambda start, won, lost, again: {"on_battle_start": start, "on_battle_won": won, "on_battle_lost": lost, "trainer_won": won, "trainer_lost": again,
                                        "missing_required_trainer": "먼저 앞 방의 관원과 겨뤄 주세요.", "missing_required_trainer_leader": "먼저 앞 방의 관원과 겨뤄 주세요.",
                                        "on_cooldown": "물 한 모금 마시고 올게요. 조금 있다가 해요.", "low_level_cap": "포켓몬 레벨이 아직 상한에 묶여 있어요.",
                                        "over_level_cap": "레벨 상한을 넘긴 포켓몬이 있어요. 상한 안의 포켓몬으로 와 주세요."}
INFO7 = {'e_g7_melissa': ('점성술 견습생 멜리사', 'Aegea Gym 7 Trainer 1', DLG7('별판 색을 다 외웠어요? 나는 아직도 헷갈려요. 한 판 해요!', '별을 더 올려다보고 와요.', '졌다! 별판에 서기 전에 같은 색이 어디 있는지 먼저 찾아봐요.', '별자리가 바뀌었나? 다시 붙어요!')),
         'e_g7_orpheus': ('신전 악사 오르페우스', 'Aegea Gym 7 Trainer 2', DLG7('수정 구슬이 울리는 소리 들었어요? 그 소리에 맞춰 한 곡 하죠!', '박자가 어긋났네요. 다시 와요.', '멋진 승부였어요. 수정 구슬은 별판 두 개의 색을 맞바꿔요. 누르고 나서 색을 다시 봐요.', '앙코르인가요? 좋아요!')),
         'e_g7_nestor': ('노예언자 네스토르', 'Aegea Gym 7 Trainer 3', DLG7('네가 올 줄 알았다. 이길지 질지도 알지. 하지만 말해 주진 않겠다!', '내 예언대로군.', '허허, 예언이 빗나갔구나. 마지막 방은 수정 구슬이 둘이다. 하나만으론 길이 안 보일 게야.', '또 왔구나. 이번에도 결말은 말하지 않겠다.')),
         'e_g7_cassandra': ('관장 카산드라', 'Aegea Leader 7', DLG7('세 별 방을 모두 지나왔네요. 나는 이 승부의 끝을 이미 봤어요. 그래도 보여 줘요, 당신이 그 끝을 바꿀 수 있는지.',
                         '내가 본 그대로네요. 별은 거짓말을 하지 않아요. 다시 와요.', '내가 본 미래가 틀렸어요. 이렇게 기쁜 실수는 처음이에요. 델포스의 별이 당신을 기억할 거예요.',
                         '또 왔군요. 배지는 이미 줬지만, 다음 승부의 끝은 나도 아직 몰라요. 한 판 더 해요!'))}
for tid, tiers in TT7.items():
    name, ident, dlg = INFO7[tid]; lead = tid == 'e_g7_cassandra'
    for t, team in tiers.items():
        sfx = '' if t == 1 else f'_t{t}'; iv = {1: 12 if lead else 8, 2: 25 if lead else 20, 3: 31 if lead else 28}[t]
        mons = [mon(sp, lv, mv, ab, nat, iv, it) for sp, lv, mv, ab, nat, it in team]
        for sp, lv, mv, ab, nat, it in team: CHECK.append((sp, lv, mv, ab))
        bag = ([{"item": "cobblemon:super_potion", "quantity": 1}] if t == 1 else [{"item": "cobblemon:hyper_potion", "quantity": 2}]) if lead else []
        trainer_files(pk, tid + sfx, name, ident, mons, dlg, kind='normal', bag=bag, item_uses=2 if lead else 0, margin=0.35 if lead else 0.5, loot='none' if lead else 'gym')
G7M = json.load(open('/tmp/eg/g7_meta.json')); tl7 = G7M['tiles']
X0, Y0, Z0, X1, Y1, Z1 = M7.g.bbox()
pk.fn('eg/g7/build', f'execute in {DIM} run forceload add {X0} {Z0} {X1} {Z1}', tell('델포스 체육관 짓는 중… 4초 기다려요', 'yellow'), f'schedule function {NS}:eg/g7/build2 80t')
RULE7 = '델포스 체육관 · 별자리 순간이동\n같은 색 별판끼리 이어져 있어요. 별판을 밟으면 짝 별판으로 순간이동해요.\n수정 구슬 버튼을 누르면 별판 두 개의 색(짝)이 서로 바뀌어요.\n동쪽 가운데 방 출구로 나간 뒤 관원을 이기면 다음 방 문이 열려요.'
VLAB = []
pk.fn('eg/g7/build2', f'execute in {DIM} run kill @e[type=minecraft:text_display,tag=cbv.egym7]',
      *[f'execute in {DIM} run place template {NS}:{n} {tx} {ty} {tz}' for n, tx, ty, tz, *_ in tl7], f'schedule function {NS}:eg/g7/build3 20t')
pk.fn('eg/g7/build3', f'execute in {DIM} run kill @e[type=minecraft:text_display,tag=cbv.egym7]',
      TXT(7.5, G + 3.6, Z7 + 5.5, RULE7).replace('cbv.egym1', 'cbv.egym7'),
      *[TXT(xb + 9.5, G + 4.5, Z7 + 0.5, f'{k}번 별 방', 'light_purple').replace('cbv.egym1', 'cbv.egym7') for k, xb in enumerate(M7.ZX, 1)],
      *VLAB,
      TXT(109.5, G + 4.6, Z7 + 0.5, '관장 카산드라 · 에스퍼 타입').replace('cbv.egym1', 'cbv.egym7'),
      f'execute in {DIM} run function {F7}/reset_world',
      f'execute in {DIM} run kill @e[type=minecraft:item,x={X0},y={Y0 - 5},z={Z0},dx={X1 - X0},dy=40,dz={Z1 - Z0}]',
      tell('델포스 체육관 건물·표시 완료. 이어서 모드 블록과 트레이너를 놓으려면 function cbv_aegea:eg/g7/build_mod', 'green'))
tsum7 = []
for k, xb in enumerate(M7.ZX, 1): tsum7 += summon_trainer(M7.TR[k][0], xb + 17, G + 1, Z7 + 5, 90)
tsum7 += summon_trainer('e_g7_cassandra', 105, G + 1, Z7, 90)
tsum7 = [t.replace('Tags:["cbv.egym"]', 'Tags:["cbv.egym7"]') for t in tsum7]
pk.fn('eg/g7/build_mod', f'execute in {DIM} run kill @e[type=rctmod:trainer,tag=cbv.egym7]',
      f'execute in {DIM} run setblock 7 {G+1} {Z7-6} cobblemon:healing_machine[facing=south]',
      f'execute in {DIM} run setblock 72 {G+1} {Z7-9} cobblemon:healing_machine[facing=south]',
      *tsum7, f'schedule function {NS}:eg/g7/build_done 40t')
pk.fn('eg/g7/build_done', f'execute in {DIM} run forceload remove {X0} {Z0} {X1} {Z1}', 'function cbv:log/write {msg:"aegea gym7 build done"}')
# 입구: 별의 관측탑 남쪽 짙은 참나무 문(330, 110~111, 624). 표지는 땅 팩이 이미 330 113 625 에 달아 놨어요.
# 문 바로 앞(330, 626)에 회랑 기둥이 서 있어서 그 기둥 하나만 치워 길을 열어요 (되돌리면 다시 세워요).
EX, EZ = 330, 626
pk.fn('eg/g7/entrance', f'execute in {TOWN} run forceload add {EX} {EZ}', f'schedule function {NS}:eg/g7/entrance2 20t')
pk.fn('eg/g7/entrance2', f'execute in {TOWN} if block {EX} 110 {EZ} minecraft:quartz_pillar if block {EX} 116 {EZ} minecraft:chiseled_quartz_block run fill {EX} 110 {EZ} {EX} 116 {EZ} minecraft:air',
      f'execute in {TOWN} run forceload remove {EX} {EZ}', f'tellraw @a[tag=cbv.admin] {T("델포스 체육관 입구 앞 기둥을 치웠어요", "green")}')
pk.fn('eg/g7/entrance_undo', f'execute in {TOWN} run forceload add {EX} {EZ}', f'schedule function {NS}:eg/g7/entrance_undo2 20t')
pk.fn('eg/g7/entrance_undo2', f'execute in {TOWN} if block {EX} 110 {EZ} minecraft:air if block {EX} 116 {EZ} minecraft:air run fill {EX} 110 {EZ} {EX} 115 {EZ} minecraft:quartz_pillar[axis=y]',
      f'execute in {TOWN} if block {EX} 115 {EZ} minecraft:quartz_pillar run setblock {EX} 116 {EZ} minecraft:chiseled_quartz_block', f'execute in {TOWN} run forceload remove {EX} {EZ}')
pk.fn('eg/g7/apply', f'function {NS}:eg/g7/build', f'function {NS}:eg/g7/entrance', f'schedule function {NS}:eg/g7/build_mod 160t',
      'function cbv:log/write {msg:"aegea gym7 apply start"}')
pk.fn('eg/g7/undo', f'execute in {DIM} run forceload add {X0} {Z0} {X1} {Z1}', f'schedule function {NS}:eg/g7/undo2 80t', f'function {NS}:eg/g7/entrance_undo')
pk.fn('eg/g7/undo2', f'execute in {DIM} run kill @e[tag=cbv.egym7]', f'execute in {DIM} run kill @e[type=rctmod:trainer,tag=cbv.egym7]',
      *[f'execute in {DIM} run fill {t[1]} {t[2]} {t[3]} {t[4]} {t[5]} {t[6]} minecraft:air' for t in tl7],
      f'execute in {DIM} run forceload remove {X0} {Z0} {X1} {Z1}', tell('델포스 체육관을 지웠어요.', 'gray'))
pk.fn('eg/g7/undo2b', f'execute in {DIM} run kill @e[tag=cbv.egym7]',
      *[f'execute in {DIM} run fill {t[1]} {t[2]} {t[3]} {t[4]} {t[5]} {t[6]} minecraft:air' for t in tl7])
pk.fn('eg/admin/test_open7', *[f'execute in {DIM} run fill {xw} {G+1} {Z7-1} {xw} {G+3} {Z7+1} air' for xw in DOORS7])
pk.fn('eg/admin/solve7', *[f'execute in {DIM} run tp @s {M7.ZX[k-1]+17}.5 {G+1} {Z7}.5 -90 0' for k in (1,)], tell('1번 별 방 관원 마당으로 옮겼어요. 2·3번 방은 eg/admin/solve7_2, solve7_3', 'green'))
pk.fn('eg/admin/solve7_2', f'execute in {DIM} run tp @s {M7.ZX[1]+17}.5 {G+1} {Z7}.5 -90 0')
pk.fn('eg/admin/solve7_3', f'execute in {DIM} run tp @s {M7.ZX[2]+17}.5 {G+1} {Z7}.5 -90 0')
pk.fn('eg/admin/tp7', f'execute in {TOWN} run tp @s 330.5 109 632.5 180 0')
