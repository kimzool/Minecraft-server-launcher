import json, os, zipfile
OUT = "/tmp/hr/out"; os.makedirs(OUT, exist_ok=True)
def pg(i, sp, lines, nxt=None, ev=None):
    p = {"id": "p%d" % i, "speaker": sp, "lines": lines}
    if ev: p["input"] = ["q.player.run_command('cbvq %s');" % ev, "q.dialogue.close();"]
    elif nxt is None: p["input"] = "q.dialogue.close();"
    else: p["input"] = "q.dialogue.set_page('p%d');" % nxt
    return p
def dlg(ev, pages, run=True):
    return [pg(i, sp, l, None if i == len(pages) - 1 else i + 1, ev if (run and i == len(pages) - 1) else None) for i, (sp, l) in enumerate(pages)]
dia, on, rules = {}, {}, []
speakers = {"hr_rock": {"name": "뜨거운 돌"}}
npcs = {}
T = lambda t: {"do": "tag", "add": t}
SND = lambda s: {"do": "run", "command": "execute as {player} at @s run playsound %s player @s ~ ~ ~ 0.8 0.8" % s}
# 화산 연구원 용암: 소문
dia["lgd_hr_rumor"] = dlg("lgd_hr_rumor", [
 ("yongam", ["요즘 밤만 되면 산에서 쇠 두드리는 소리가 나요.", "바람 소리라기엔 너무 규칙적이에요. 땡, 땡, 하고요."]),
 ("yongam", ["낮에 재 보니 산길 세 군데 돌이 한밤에도 식지 않더라고요.", "산 아래 들머리, 서쪽 기슭, 그리고 꼭대기 쪽 검은 비탈이에요."]),
 ("yongam", ["산이 무언가를 품고 있는 게 아닐까요.", "뜨거운 돌을 다 찾으면… 대장장이 망치 씨가 뭔가 알 거예요."])])
on["lgd_hr_rumor"] = [T("cbv.q.hr0"), {"do": "journal", "region": "hanul", "type": "legend", "key": "legend:heatran:rumor", "text": "불씨섬 화산 연구원 용암에게서 밤마다 산이 쇳소리를 낸다는 이야기를 들었다. 산길 세 곳의 돌이 식지 않는다고 한다."}]
rules.append({"npc": "yongam", "when": {"not_tag": "cbv.q.hr0"}, "dialogue": "lgd_hr_rumor"})
ROCKS = [
 (1, [557, 78, 75], ["돌 표면이 아지랑이처럼 일렁인다.", "손을 대기도 전에 열기가 밀려온다. 한밤에도 식지 않을 것 같다."]),
 (2, [472, 85, 30], ["테라코타 사이에 박힌 돌이 붉게 숨 쉬듯 빛난다.", "산 안쪽과 이어져 있는 것 같다."]),
 (3, [522, 110, 4], ["검은 비탈의 돌에서 쇠 냄새가 난다.", "멀리 분화구 쪽에서 낮은 쇳소리가 울린다."]),
]
for n, pos, lines in ROCKS:
    k = "hr_rock%d" % n
    npcs[k] = {"tag": "cbv.q." + k, "idle": "lgd_hr_rock_idle"}
    dia["lgd_hr_rock%d" % n] = dlg("lgd_hr_rock%d" % n, [("hr_rock", lines)])
    on["lgd_hr_rock%d" % n] = [T("cbv.q.hr_r%d" % n), SND("minecraft:block.lava.pop"), {"do": "journal", "region": "hanul", "type": "legend", "key": "legend:heatran:rock%d" % n, "text": "불씨섬 산길에서 식지 않는 돌을 찾았다. (%d / 3)" % n}]
    rules.append({"npc": k, "when": {"tag": "cbv.q.hr0", "not_tag": "cbv.q.hr_r%d" % n}, "dialogue": "lgd_hr_rock%d" % n})
dia["lgd_hr_rock_idle"] = dlg("", [("hr_rock", ["열기가 올라오는 돌이다. 오래 만지고 있기는 어렵다."])], run=False)
json.dump({"speakers": speakers, "npcs": npcs, "dialogues": dia, "on": on, "rules": rules}, open(OUT + "/quest_add.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# ---- legend ----
L = {"id": "heatran", "name": "히드런", "pokemon": "heatran level=45", "dim": "cbv:hanul", "pos": [534.5, 141, 35.5], "yaw": 0, "radius": 14, "keep": 48,
 "title": "lgd_heatran", "region_name": "한울지방", "moves": ["lavaplume", "earthpower", "ironhead", "firefang"],
 "need": {"badges": 0, "tags": ["cbv.q.hr0", "cbv.q.hr_r1", "cbv.q.hr_r2", "cbv.q.hr_r3"], "lead_type": "steel"},
 "when": {"time": [13000, 23000], "weather": "any"}, "once": True, "retry_minutes": 30, "return_minutes": 60, "linger_seconds": 60,
 "appear": {"title": "✦", "subtitle": "분화구 가장자리에서 쇳소리가 울린다", "sound": "minecraft:block.anvil.land"},
 "refuse": "분화구는 조용하다. 방울이 떨리다 멎는다. 아직 갖추지 못한 것이 있는 것 같다.",
 "note": {"title": "식지 않는 산의 이야기", "clues": [
   {"id": "night", "text": "화산 연구원 용암: 밤마다 산에서 쇠 두드리는 소리가 난다. 산의 무언가는 해가 진 뒤에만 깨어난다.", "auto_tags": ["cbv.q.hr0"], "auto_line": "용암의 이야기가 전설 노트에 적혔다."},
   {"id": "rocks", "text": "산길 세 곳의 식지 않는 돌은 같은 박자로 뛰고 있었다. 그 열기는 분화구 가장자리로 이어진다.", "auto_tags": ["cbv.q.hr_r1", "cbv.q.hr_r2", "cbv.q.hr_r3"], "auto_line": "세 돌의 열기가 전설 노트에 적혔다. 대장장이 망치에게 가 보자."},
   {"id": "lead", "text": "대장장이 망치: 쇠를 다루는 녀석을 앞세워라. 강철 포켓몬을 맨 앞에 세우자."},
   {"id": "key", "text": "「식지 않는 쇠방울」을 받았다. 밤에 방울을 지닌 채 분화구 가장자리에 서면 된다."}]},
 "key": {"clue": "key", "item": "minecraft:bell", "components": {
   "minecraft:custom_name": json.dumps({"text": "식지 않는 쇠방울", "color": "#F59E0B", "bold": True, "italic": False}, ensure_ascii=False),
   "minecraft:lore": [json.dumps({"text": "세 돌의 열기를 기억하는 쇠로 친 방울", "color": "gray", "italic": False}, ensure_ascii=False),
                      json.dumps({"text": "받은 사람만 쓸 수 있어요", "color": "dark_gray", "italic": False}, ensure_ascii=False)],
   "minecraft:enchantment_glint_override": True, "minecraft:max_stack_size": 1}},
 "journal": {"region": "hanul", "meet": "밤의 분화구 가장자리에서 식지 않는 산의 심장과 마주 섰다.", "catch": "식지 않는 산의 심장이 내 곁에서 뛰기 시작했다.", "release": "그 포켓몬을 다시 산의 품으로 돌려보냈다."}}
json.dump({"legends": [L]}, open(OUT + "/legend_add.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([{"id": "lgd_heatran", "name": "♨ 식지 않는 산의 심장", "grade": "transcend", "hidden": True, "desc": "불씨섬 화산 깊은 곳에서 뛰던 심장을 맞이했다. 서버에 단 한 명만 가질 수 있다.", "hint": "초월 칭호. 서버에 단 한 명만 가질 수 있어요.", "gradient": ["#3A2A2A", "#C2410C", "#F59E0B"], "condition": {"type": "manual"}}],
          open(OUT + "/titles_add.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# ---- datapack ----
def tr(sp, line, col="white"):
    return "tellraw @s " + json.dumps([{"text": "[%s] " % sp, "color": "gold"}, {"text": line, "color": col}], ensure_ascii=False)
F = {}
F["smith"] = "\n".join([
 "# 대장장이 망치: 뜨거운 돌 세 개를 다 찾은 사람 (cbv_fc:q/hearth 맨 앞에서 부름)",
 "execute unless entity @s[tag=cbv.q.hr_r1,tag=cbv.q.hr_r2,tag=cbv.q.hr_r3,tag=!cbv.q.hr_bell] run return 0",
 tr("대장장이 망치", "그 돌 셋을 다 만져 봤다고? 허, 산의 심장 소리를 들었구먼."),
 tr("대장장이 망치", "그건 쇠를 다루는 녀석이야. 강철 포켓몬을 앞세워야 얼굴을 보여 줄 거다."),
 "execute if items entity @s container.* minecraft:iron_ingot run return run function cbv_hr:forge",
 tr("대장장이 망치", "철 주괴 하나만 가져와. 그 열기를 기억하는 쇠로 방울을 하나 쳐 주지."),
 "playsound minecraft:block.anvil.place player @s ~ ~ ~ 0.5 1.2"])
F["forge"] = "\n".join([
 "cbvlegend clue @s heatran night",
 "cbvlegend clue @s heatran rocks",
 "cbvlegend clue @s heatran lead",
 "cbvlegend key @s heatran",
 "execute unless items entity @s container.* minecraft:bell[minecraft:custom_data~{cbv_legend_key:\"heatran\"}] run return run " + tr("대장장이 망치", "…불이 덜 올랐군. 잠시 뒤에 다시 말을 걸어 줘."),
 "clear @s minecraft:iron_ingot 1",
 "playsound minecraft:block.anvil.use player @s ~ ~ ~ 1 0.9",
 "tag @s add cbv.q.hr_bell",
 tr("대장장이 망치", "자, 「식지 않는 쇠방울」이야. 밤에 그걸 지니고 분화구 가장자리로 가 봐."),
 tr("대장장이 망치", "방울이 울리면 산이 대답할 거야.")])
place = ["# 뜨거운 돌 세 개 놓기: function cbv_hr:place (다시 해도 겹치지 않아요)"]
place2 = []
for n, (x, y, z), _ in ROCKS:
    place.append("execute in cbv:hanul run forceload add %d %d" % (x, z))
    sel = "@e[type=minecraft:interaction,tag=cbv.q.hr_rock%d]" % n
    place2 += ["execute in cbv:hanul run setblock %d %d %d minecraft:magma_block" % (x, y, z),
               "execute in cbv:hanul unless entity %s run summon minecraft:interaction %.1f %d %.1f {width:1.2f,height:1.2f,response:1b,Tags:[\"cbv.npc\",\"cbv.q.hr_rock%d\"]}" % (sel, x + 0.5, y, z + 0.5, n),
               "execute in cbv:hanul run tag @e[type=minecraft:interaction,tag=cbv.q.hr_rock%d,limit=1] add cbv.hr_keep" % n,
               "execute in cbv:hanul run kill @e[type=minecraft:interaction,tag=cbv.q.hr_rock%d,tag=!cbv.hr_keep]" % n,
               "execute in cbv:hanul run tag @e[type=minecraft:interaction,tag=cbv.hr_keep] remove cbv.hr_keep",
               "execute in cbv:hanul run forceload remove %d %d" % (x, z)]
place.append("schedule function cbv_hr:place2 100t")
place2.append('tellraw @a[tag=cbv.admin] {"text":"[히드런] 뜨거운 돌 3개 놓기 끝","color":"gray"}')
F["place"] = "\n".join(place); F["place2"] = "\n".join(place2)
z = zipfile.ZipFile(OUT + "/cbv_heatran.zip", "w", zipfile.ZIP_DEFLATED)
z.writestr("pack.mcmeta", json.dumps({"pack": {"pack_format": 48, "description": "cbv 히드런 (뜨거운 돌, 대장장이 쇠방울)"}}, ensure_ascii=False))
for k, v in F.items(): z.writestr("data/cbv_hr/function/%s.mcfunction" % k, v + "\n")
z.close()
print(len(dia), len(on), len(rules), list(F))
